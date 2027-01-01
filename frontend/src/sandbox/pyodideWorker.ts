/// <reference lib="webworker" />
import * as Comlink from "comlink";
import { loadPyodide, type PyodideInterface } from "pyodide";
import { codigoConImports } from "./importsCapstone";
import type { PyProxy } from "pyodide/ffi";
import type {
  RunRequest,
  RunResult,
  CellResult,
  KernelInfo,
  RunTestsRequest,
  RunTestsResult,
  RunCapstoneTestsRequest,
  TestVerdict,
} from "./types";
import { limpiarTraceback } from "./traceback";
import { textoDescarga } from "./descarga";
import { DescargaError } from "./watchdog";

const PYODIDE_INDEX_URL = "https://cdn.jsdelivr.net/pyodide/v0.26.4/full/";

/**
 * Salida en vivo. Con el worker bloqueado en codigo sincrono no hay temporizador
 * que valga, asi que el ritmo se decide al escribir cada linea: dentro de cada
 * ventana se envian las primeras tandas al momento (un programa que imprime
 * poco se ve linea a linea) y el resto se acumula hasta la siguiente ventana.
 * Sin este tope, un `print` dentro de un `while True:` mandaria millones de
 * mensajes y saturaria el hilo principal, boton Detener incluido.
 */
const VENTANA_SALIDA_MS = 250;
const ENVIOS_POR_VENTANA = 25;
/** Tanda maxima en vivo: basta para ver que un bucle se repite. */
const MAX_LINEAS_EN_VIVO = 200;
/** Lineas de stdout que se guardan; de ahi para arriba se olvidan las antiguas. */
const MAX_LINEAS_STDOUT = 10_000;

/**
 * Ejecuta una celda como Jupyter: muestra las graficas que queden abiertas y
 * devuelve el valor de la ultima linea. Se compila con una ruta de `/_pyodide/`
 * para que `limpiarTraceback` quite estos frames del error del alumno.
 */
const EJECUTOR_DE_CELDAS = `
import json as _json, sys as _sys
from pyodide.code import eval_code_async as _eval_celda

_MAX_VALOR = 20_000

def _pycode_valor(valor):
    # Lo que devuelve plt.plot(...) no dice nada: la grafica ya esta en pantalla.
    uno = valor[0] if isinstance(valor, (list, tuple)) and valor else valor
    if valor is None or type(uno).__module__.startswith('matplotlib'):
        return {}
    texto = repr(valor)
    if len(texto) > _MAX_VALOR:
        texto = texto[:_MAX_VALOR] + '... (recortado)'
    if type(valor).__module__.startswith('pandas') and hasattr(valor, '_repr_html_'):
        return {'texto': texto, 'html': valor._repr_html_()}
    return {'texto': texto}

async def _pycode_celda(codigo, espacio):
    try:
        valor = await _eval_celda(codigo, espacio, filename='<celda>')
        return _json.dumps(_pycode_valor(valor))
    finally:
        plt = _sys.modules.get('matplotlib.pyplot')
        if plt:
            plt.show()
            plt.close('all')
        _sys.stdout.flush()
`;

class Kernel {
  private py: PyodideInterface | null = null;
  private avisar: (texto: string) => void = () => {};
  private stdoutBuf: string[] = [];
  private stderrBuf: string[] = [];
  private stdoutOmitidas = 0;
  private enVivo: ((lineas: string[]) => void) | null = null;
  private pendientes: string[] = [];
  private inicioVentana = 0;
  private enviosEnVentana = 0;
  /** Variables que comparten las celdas de un cuaderno. */
  private celdas: PyProxy | null = null;

  async init(avisar?: (texto: string) => void): Promise<KernelInfo> {
    if (avisar) this.avisar = avisar;
    if (this.py) return { ready: true, pyodideVersion: this.py.version };
    this.py = await loadPyodide({
      indexURL: PYODIDE_INDEX_URL,
      stdout: (line) => this.alEscribir(line),
      stderr: (line) => this.stderrBuf.push(line),
    });
    // Registra el modulo `pycode` con helpers para Track 2 (datasets).
    // Uso desde el editor:
    //   df = await pycode.load_dataset("iris")
    // La carga del CDN de pandas la dispara loadPackagesFromImports cuando
    // el codigo del estudiante haga `import pandas as pd`.
    await this.py.runPythonAsync(`
import sys, types, warnings

# pandas emite un DeprecationWarning de pyarrow al importarse ("Pyarrow will
# become a required dependency of pandas...") que Pyodide manda a stderr y
# acaba mezclado con la salida del alumno: parece un error suyo. Lo
# silenciamos por mensaje, no de forma global — cualquier otro warning
# (incluidos los del codigo del alumno) sigue viendose.
warnings.filterwarnings(
    'ignore',
    message=r'(?s).*[Pp]yarrow will become a required dependency.*',
    category=DeprecationWarning,
)

if 'pycode' not in sys.modules:
    _mod = types.ModuleType('pycode')

    async def load_dataset(slug):
        """Carga un dataset curado como pandas.DataFrame.

        Hace fetch a /api/v1/datasets/{slug}/csv (endpoint publico de PyCode).
        Usa await porque el browser no expone HTTP sincrónico.
        """
        from pyodide.http import pyfetch
        import io
        import pandas as pd
        response = await pyfetch(f'/api/v1/datasets/{slug}/csv')
        if response.status != 200:
            raise FileNotFoundError(
                f'Dataset no encontrado: {slug!r} (status {response.status})'
            )
        text = await response.string()
        return pd.read_csv(io.StringIO(text))

    async def llm_complete(prompt, system='Eres un asistente conciso y útil.',
                           max_tokens=256, temperature=0.4):
        """Llama a un LLM real vía el proxy del backend (Track 5).

        Hace POST a /api/v1/ai/complete con el token de sesión. Devuelve el
        texto de la respuesta del modelo. Requiere sesión iniciada; esta
        rate-limited y con tope de tokens en el backend.
        """
        from pyodide.http import pyfetch
        import js
        import json
        token = getattr(js, 'pycodeAuthToken', '') or ''
        headers = {'Content-Type': 'application/json'}
        if token:
            headers['Authorization'] = 'Bearer ' + token
        body = json.dumps({
            'prompt': prompt, 'system': system,
            'max_tokens': max_tokens, 'temperature': temperature,
        })
        response = await pyfetch(
            '/api/v1/ai/complete', method='POST', headers=headers, body=body
        )
        if response.status in (401, 403):
            raise PermissionError('Necesitas iniciar sesión para usar el LLM.')
        if response.status != 200:
            raise RuntimeError(f'El proxy LLM devolvió status {response.status}')
        data = await response.json()
        return data['completion']

    _mod.load_dataset = load_dataset
    _mod.llm_complete = llm_complete
    sys.modules['pycode'] = _mod
`);
    return { ready: true, pyodideVersion: this.py.version };
  }

  /**
   * Baja las librerias que importa el codigo, avisando de cuales son. Pyodide no
   * lanza si una falla: solo lo dice por `errorCallback` y el alumno acababa
   * viendo un "No module named 'matplotlib'" que no es error suyo.
   */
  private async cargarLibrerias(codigo: string): Promise<void> {
    let fallo = "";
    await this.py!.loadPackagesFromImports(codigo, {
      messageCallback: (m) => {
        const texto = textoDescarga(m);
        if (texto) this.avisar(texto);
      },
      errorCallback: (m) => {
        fallo = m;
      },
    });
    if (fallo) {
      console.error("No se pudo cargar una libreria:", fallo);
      throw new DescargaError();
    }
  }

  private alEscribir(line: string): void {
    this.stdoutBuf.push(line);
    if (this.stdoutBuf.length > 2 * MAX_LINEAS_STDOUT) {
      const sobran = this.stdoutBuf.length - MAX_LINEAS_STDOUT;
      this.stdoutBuf.splice(0, sobran);
      this.stdoutOmitidas += sobran;
    }
    // Los PNG de matplotlib viajan por stdout pero se muestran como imagen al
    // terminar; en vivo solo estorbarian.
    if (!this.enVivo || line.startsWith("<<MATPLOTLIB_PNG:")) return;
    this.pendientes.push(line);
    if (this.pendientes.length > 2 * MAX_LINEAS_EN_VIVO) {
      this.pendientes.splice(0, this.pendientes.length - MAX_LINEAS_EN_VIVO);
    }
    const ahora = performance.now();
    if (ahora - this.inicioVentana >= VENTANA_SALIDA_MS) {
      this.inicioVentana = ahora;
      this.enviosEnVentana = 0;
    }
    if (this.enviosEnVentana < ENVIOS_POR_VENTANA) {
      this.enVivo(this.pendientes);
      this.pendientes = [];
      this.enviosEnVentana++;
    }
  }

  /** stdout completo, avisando si hubo que olvidar el principio. */
  private stdoutFinal(): string {
    const texto = this.stdoutBuf.join("\n");
    if (this.stdoutOmitidas === 0) return texto;
    return `[... ${this.stdoutOmitidas} líneas anteriores omitidas ...]\n${texto}`;
  }

  /**
   * Guarda el token de acceso del usuario en el scope global del worker para
   * que `pycode.llm_complete` lo incluya en el header Authorization al llamar
   * al proxy LLM. Se empuja desde el hilo principal antes de cada ejecucion
   * (el worker no puede leer localStorage).
   */
  async setAuthToken(token: string): Promise<void> {
    (self as unknown as Record<string, unknown>).pycodeAuthToken = token || "";
  }

  /**
   * Configura matplotlib lazy: backend Agg + hook plt.show() que emite
   * PNG base64 en stdout con marker. Solo corre cuando el codigo del
   * estudiante importa matplotlib (detectado por loadPackagesFromImports).
   * Idempotente — re-ejecutar no rompe nada.
   */
  private graficasListas = false;
  private async setupMatplotlibHookIfLoaded(): Promise<void> {
    if (!this.py) return;
    // Solo aplica el hook si matplotlib quedo cargado (sino, no perdamos
    // tiempo importandolo desde Python). Pyodide expone loadedPackages.
    const loaded = (this.py as unknown as { loadedPackages?: Record<string, string> })
      .loadedPackages;
    if (!loaded || !("matplotlib" in loaded)) return;
    if (!this.graficasListas) this.avisar("Preparando las gráficas");
    await this.py.runPythonAsync(`
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as _plt
import io as _io
import base64 as _b64

if not getattr(_plt.show, '_pycode_patched', False):
    def _pycode_show(*args, **kwargs):
        # Como el show() de verdad: todas las figuras abiertas, en su orden.
        for _numero in _plt.get_fignums():
            fig = _plt.figure(_numero)
            if fig.get_axes():
                buf = _io.BytesIO()
                fig.savefig(buf, format='png', bbox_inches='tight', dpi=150)
                encoded = _b64.b64encode(buf.getvalue()).decode('ascii')
                print(f'<<MATPLOTLIB_PNG:{encoded}>>')
            _plt.close(fig)
    _pycode_show._pycode_patched = True
    _plt.show = _pycode_show

# Las que dejo abiertas una ejecucion que fallo no son de esta.
_plt.close('all')
`);
    this.graficasListas = true;
  }

  async run(
    { code, timeoutMs = 30_000 }: RunRequest,
    latido?: () => void,
    salida?: (lineas: string[]) => void,
  ): Promise<RunResult> {
    return this.ejecutar(
      async () => {
        await this.py!.runPythonAsync(code);
        // Quien olvida plt.show() tambien ve su grafica, como en los cuadernos.
        if (this.graficasListas) await this.py!.runPythonAsync("_plt.show()", { filename: "/_pyodide/show.py" });
      },
      code,
      timeoutMs,
      latido,
      salida,
    );
  }

  async runCell(
    { code, timeoutMs = 30_000 }: RunRequest,
    latido?: () => void,
  ): Promise<CellResult> {
    if (!this.py) await this.init();
    if (!this.celdas) {
      this.celdas = this.py!.toPy({ __name__: "__main__" }) as PyProxy;
      await this.py!.runPythonAsync(EJECUTOR_DE_CELDAS, { filename: "/_pyodide/celdas.py" });
    }
    const correr = this.py!.globals.get("_pycode_celda");
    let valor: { texto?: string; html?: string } = {};
    try {
      const resultado = await this.ejecutar(
        async () => {
          const json = (await correr(code, this.celdas)) as string;
          valor = JSON.parse(json);
        },
        code,
        timeoutMs,
        latido,
      );
      return { ...resultado, valor: valor.texto, valorHtml: valor.html };
    } finally {
      correr.destroy();
    }
  }

  async reiniciarCeldas(): Promise<void> {
    this.celdas?.destroy();
    this.celdas = null;
  }

  private async ejecutar(
    correr: () => Promise<unknown>,
    code: string,
    timeoutMs: number,
    latido?: () => void,
    salida?: (lineas: string[]) => void,
  ): Promise<RunResult> {
    if (!this.py) await this.init();
    this.stdoutBuf = [];
    this.stderrBuf = [];
    this.stdoutOmitidas = 0;
    this.pendientes = [];
    this.enviosEnVentana = 0;
    // La salida en vivo NO es un latido: si lo fuera, un `print` dentro de un
    // bucle infinito mantendria vivo el worker para siempre.
    this.enVivo = salida ?? null;
    const start = performance.now();
    let timedOut = false;
    let timer: number | undefined;

    // Carga numpy/pandas/etc desde el CDN de Pyodide si el codigo los importa.
    // Fuera del try: si falla, no es un error del codigo del alumno.
    await this.cargarLibrerias(code);
    try {
      // Si matplotlib quedo cargado, monta el hook de plt.show().
      await this.setupMatplotlibHookIfLoaded();
      // Ultimo aviso antes de meternos en el codigo del alumno: si es sincrono
      // y no termina, este hilo no vuelve y el limite duro lo aplica el hilo
      // principal (issue #32).
      this.avisar("");
      latido?.();
      // El limite cuenta desde aqui: descargar las librerias depende de la
      // conexion, no del codigo del alumno.
      const timeoutPromise = new Promise<never>((_, reject) => {
        timer = self.setTimeout(() => {
          timedOut = true;
          reject(new Error(`Timeout (${timeoutMs}ms)`));
        }, timeoutMs);
      });
      await Promise.race([correr(), timeoutPromise]);
      const { stdout, images } = extractImagesFromStdout(this.stdoutFinal());
      return {
        ok: true,
        stdout,
        stderr: this.stderrBuf.join("\n"),
        durationMs: performance.now() - start,
        timedOut: false,
        images,
      };
    } catch (err) {
      // Sin los frames internos de Pyodide: el alumno ve su linea y su error.
      const msg = limpiarTraceback(err instanceof Error ? err.message : String(err));
      const { stdout, images } = extractImagesFromStdout(this.stdoutFinal());
      return {
        ok: false,
        stdout,
        stderr:
          this.stderrBuf.join("\n") +
          (this.stderrBuf.length ? "\n" : "") +
          msg,
        durationMs: performance.now() - start,
        timedOut,
        error: msg,
        images,
      };
    } finally {
      if (timer !== undefined) self.clearTimeout(timer);
      this.enVivo = null;
      this.pendientes = [];
    }
  }

  async runTests(
    { studentCode, tests, timeoutMs = 30_000 }: RunTestsRequest,
    latido?: () => void,
  ): Promise<RunTestsResult> {
    if (!this.py) await this.init();
    const start = performance.now();
    const verdicts: TestVerdict[] = [];

    // Pre-carga paquetes (numpy, pandas, etc.) escaneando los imports de
    // studentCode + todos los tests en una sola pasada. Los paquetes
    // quedan disponibles en el runtime de Pyodide para el resto de la
    // sesion; los namespaces frescos por test no los pierden.
    const allCode =
      studentCode + "\n" + tests.map((t) => t.code).join("\n");
    await this.cargarLibrerias(allCode);
    this.avisar("");

    // Cada test corre en un namespace fresco para aislar efectos
    // secundarios entre tests. Concatenamos studentCode + test.code y
    // tratamos "no excepción" como pass.
    //
    // Capturamos el stdout del código del estudiante en `_salida` para que
    // los tests de ejercicios tipo "imprime X" (Track 1) puedan verificar la
    // salida (`assert '...' in _salida`). Se resetea al inicio de cada test
    // (namespace fresco) y se restaura tras correr el código; si el código
    // del estudiante lanza, el siguiente test lo resetea igual.
    for (const test of tests) {
      const ns = this.py!.toPy({});
      const program =
        `import sys as _sys, io as _io\n_sys.stdout = _io.StringIO()\n` +
        `${studentCode}\n` +
        `_salida = _sys.stdout.getvalue()\n_sys.stdout = _sys.__stdout__\n\n` +
        `${test.code}\n`;
      let timer: number | undefined;
      let timedOut = false;
      const timeoutPromise = new Promise<never>((_, reject) => {
        timer = self.setTimeout(() => {
          timedOut = true;
          reject(new Error(`Timeout (${timeoutMs}ms)`));
        }, timeoutMs);
      });
      try {
        // Un latido por test: el limite duro del hilo principal es "tiempo sin
        // dar senales", no tiempo total, asi que una tanda larga de tests
        // lentos (sklearn) no se mata mientras siga avanzando.
        latido?.();
        await Promise.race([
          this.py!.runPythonAsync(program, { globals: ns }),
          timeoutPromise,
        ]);
        verdicts.push({ name: test.name, passed: true });
      } catch (err) {
        const raw = limpiarTraceback(err instanceof Error ? err.message : String(err));
        verdicts.push({
          name: test.name,
          passed: false,
          errorMessage: timedOut ? `Timeout (${timeoutMs}ms)` : truncateError(raw),
        });
      } finally {
        if (timer !== undefined) self.clearTimeout(timer);
        try {
          ns.destroy();
        } catch {
          /* ns ya liberado */
        }
      }
    }

    return {
      total: tests.length,
      passed: verdicts.filter((v) => v.passed).length,
      verdicts,
      durationMs: performance.now() - start,
    };
  }

  async runCapstoneTests(
    { files, tests, timeoutMs = 30_000 }: RunCapstoneTestsRequest,
    latido?: () => void,
  ): Promise<RunTestsResult> {
    if (!this.py) await this.init();
    const start = performance.now();
    const verdicts: TestVerdict[] = [];

    // Escribe cada archivo del estudiante en el FS de Pyodide y mete
    // /home/pyodide en sys.path para que los imports relativos entre
    // modulos funcionen (`from reports import total_ventas`).
    const baseDir = "/home/pyodide/capstone";
    try {
      this.py!.FS.mkdir(baseDir);
    } catch {
      // ya existe
    }
    // Limpia archivos previos del capstone
    try {
      const prev = this.py!.FS.readdir(baseDir) as string[];
      for (const name of prev) {
        if (name === "." || name === "..") continue;
        try {
          this.py!.FS.unlink(`${baseDir}/${name}`);
        } catch {
          /* ignora */
        }
      }
    } catch {
      /* dir nuevo */
    }
    for (const f of files) {
      const safeName = f.path.replace(/[\\/]/g, "_");
      this.py!.FS.writeFile(`${baseDir}/${safeName}`, f.content);
    }

    // Anade el dir a sys.path una vez
    await this.py!.runPythonAsync(
      `import sys\nif '${baseDir}' not in sys.path: sys.path.insert(0, '${baseDir}')`
    );

    // Pre-carga paquetes (numpy/pandas/etc.) desde los archivos del
    // estudiante + los tests, antes de empezar el loop.
    for (const codigo of codigoConImports(files, tests)) {
      await this.cargarLibrerias(codigo);
    }
    this.avisar("");

    for (const test of tests) {
      const ns = this.py!.toPy({});
      // Limpia el cache de modulos del estudiante para que cada test
      // empiece con un import fresco — evita estado compartido entre tests.
      // Los tests del capstone son responsables de sus propios imports
      // (`from store import SalesStore`, `from reports import ...`).
      const program =
        `import sys\n` +
        `for _mod in list(sys.modules):\n` +
        `    _path = getattr(sys.modules[_mod], '__file__', None) or ''\n` +
        `    if _path.startswith('${baseDir}'):\n` +
        `        del sys.modules[_mod]\n` +
        `${test.code}\n`;

      let timer: number | undefined;
      let timedOut = false;
      const timeoutPromise = new Promise<never>((_, reject) => {
        timer = self.setTimeout(() => {
          timedOut = true;
          reject(new Error(`Timeout (${timeoutMs}ms)`));
        }, timeoutMs);
      });
      try {
        latido?.();
        await Promise.race([
          this.py!.runPythonAsync(program, { globals: ns }),
          timeoutPromise,
        ]);
        verdicts.push({ name: test.name, passed: true });
      } catch (err) {
        const raw = limpiarTraceback(err instanceof Error ? err.message : String(err));
        verdicts.push({
          name: test.name,
          passed: false,
          errorMessage: timedOut
            ? `Timeout (${timeoutMs}ms)`
            : truncateError(raw),
        });
      } finally {
        if (timer !== undefined) self.clearTimeout(timer);
        try {
          ns.destroy();
        } catch {
          /* ns ya liberado */
        }
      }
    }

    return {
      total: tests.length,
      passed: verdicts.filter((v) => v.passed).length,
      verdicts,
      durationMs: performance.now() - start,
    };
  }
}

function truncateError(msg: string, maxLines = 6): string {
  const lines = msg.split("\n");
  if (lines.length <= maxLines) return msg;
  return [...lines.slice(0, 2), "...", ...lines.slice(-3)].join("\n");
}

// Extrae PNGs base64 emitidos por el hook de plt.show() en stdout.
// El hook imprime `<<MATPLOTLIB_PNG:BASE64DATA>>`; capturamos cada match
// y devolvemos el stdout SIN los markers para que el editor no muestre
// la data binaria como texto.
const MPL_PNG_REGEX = /<<MATPLOTLIB_PNG:([A-Za-z0-9+/=]+)>>/g;

function extractImagesFromStdout(stdout: string): {
  stdout: string;
  images: string[];
} {
  const images: string[] = [];
  let m: RegExpExecArray | null;
  MPL_PNG_REGEX.lastIndex = 0;
  while ((m = MPL_PNG_REGEX.exec(stdout)) !== null) {
    images.push(m[1]);
  }
  const cleaned = stdout.replace(MPL_PNG_REGEX, "").replace(/\n{3,}/g, "\n\n");
  return { stdout: cleaned.trim() === "" && images.length > 0 ? "" : cleaned, images };
}

Comlink.expose(new Kernel());
