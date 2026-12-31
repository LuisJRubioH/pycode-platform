import { useState } from 'react'
import { Check, RotateCcw } from 'lucide-react'
import EditorCelda from '../cuaderno/EditorCelda'
import Markdown from '../Markdown'
import { getSandbox } from '../../sandbox'
import { api } from '../../services/api'

interface Props {
  tema: string
  slug: string
  inicial: string
  tests: string
}

type Estado =
  | { tipo: 'quieto' | 'corriendo' | 'correcto' }
  | { tipo: 'falla'; mensaje: string }

// Lineas que `runTests` pone antes del codigo del alumno.
const LINEAS_PREVIAS = 2

/**
 * Corre las comprobaciones una a una para que el error diga cual fallo y, si
 * viene de dentro de una funcion del alumno, en que linea. Sin esto se leia un
 * "AssertionError" a secas o un traceback con lineas que el no escribio.
 */
const comprobaciones = (tests: string) => `
import ast as _ast, traceback as _tb
_t = ${JSON.stringify(tests)}
for _n in _ast.parse(_t).body:
    _f = _ast.get_source_segment(_t, _n)
    try:
        exec(compile(_ast.Module([_n], []), "<comprobacion>", "exec"), globals())
    except AssertionError as _e:
        raise AssertionError(str(_e) or "No se cumple: " + _f.removeprefix("assert ")) from None
    except Exception as _e:
        _l = [_m.lineno for _m in _tb.extract_tb(_e.__traceback__) if _m.filename == "<exec>"][1:]
        _d = f" (línea {_l[-1] - ${LINEAS_PREVIAS}} de tu código)" if _l else ""
        raise AssertionError(
            f"Al comprobar: {_f.removeprefix('assert ')}\\n{type(_e).__name__}: {_e}{_d}"
        ) from None
`

/** La comprobacion que fallo, o el error del codigo con sus numeros de linea. */
function mensajeDe(error: string): string {
  const marca = '\nAssertionError: '
  const fallo = error.lastIndexOf(marca)
  if (fallo >= 0) return error.slice(fallo + marca.length).trim()
  return error
    .trim()
    .replace(/(File "<exec>", line )(\d+)/g, (_, antes, n) => antes + (Number(n) - LINEAS_PREVIAS))
    .replace(/File "<exec>"/g, 'Tu código')
}

export default function EjercicioReferencia({ tema, slug, inicial, tests }: Props) {
  const [codigo, setCodigo] = useState(inicial)
  const [estado, setEstado] = useState<Estado>({ tipo: 'quieto' })
  const [solucion, setSolucion] = useState<string | null>(null)
  const [errorSolucion, setErrorSolucion] = useState(false)
  const corriendo = estado.tipo === 'corriendo'

  const comprobar = async () => {
    setEstado({ tipo: 'corriendo' })
    try {
      const { verdicts } = await getSandbox().runTests(codigo, [
        { name: slug, code: comprobaciones(tests) },
      ])
      const [veredicto] = verdicts
      setEstado(
        veredicto.passed
          ? { tipo: 'correcto' }
          : { tipo: 'falla', mensaje: mensajeDe(veredicto.errorMessage ?? '') }
      )
    } catch (e) {
      setEstado({ tipo: 'falla', mensaje: e instanceof Error ? e.message : String(e) })
    }
  }

  const verSolucion = async () => {
    setErrorSolucion(false)
    try {
      const res = await api.get(`/referencia/${tema}/${slug}/solucion`)
      if (!res.ok) throw new Error(`status ${res.status}`)
      setSolucion(((await res.json()) as { solucion: string }).solucion)
    } catch {
      setErrorSolucion(true)
    }
  }

  return (
    <section aria-label="Tu solución" className="space-y-3">
      <div className="overflow-hidden rounded-lg border border-borde-control">
        <EditorCelda
          valor={codigo}
          etiqueta="Código del ejercicio"
          onCambio={(v) => {
            setCodigo(v)
            if (!corriendo) setEstado({ tipo: 'quieto' })
          }}
        />
      </div>
      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          onClick={comprobar}
          disabled={corriendo}
          className="btn-primary inline-flex items-center gap-2 text-sm"
        >
          <Check className="h-4 w-4" aria-hidden="true" />
          {corriendo ? 'Comprobando...' : 'Comprobar'}
        </button>
        <button
          type="button"
          onClick={() => {
            setCodigo(inicial)
            setEstado({ tipo: 'quieto' })
          }}
          disabled={corriendo || codigo === inicial}
          className="btn-secondary inline-flex items-center gap-2 text-sm"
        >
          <RotateCcw className="h-4 w-4" aria-hidden="true" />
          Empezar de nuevo
        </button>
        {solucion === null && (
          <button type="button" onClick={verSolucion} className="btn-secondary text-sm">
            Ver solución
          </button>
        )}
      </div>

      <div role="status">
        {corriendo && (
          <p className="text-sm text-texto-suave">
            La primera vez tarda unos segundos: se carga Python en tu navegador.
          </p>
        )}
        {estado.tipo === 'correcto' && (
          <p className="rounded-lg bg-exito-fondo p-3 font-semibold text-exito">Correcto</p>
        )}
        {estado.tipo === 'falla' && (
          <div className="rounded-lg bg-error-fondo p-3 text-error">
            <p className="font-semibold">Todavía no</p>
            <pre className="mt-1 overflow-x-auto whitespace-pre-wrap font-mono text-sm">
              {estado.mensaje}
            </pre>
          </div>
        )}
      </div>

      {errorSolucion && (
        <p role="alert" className="text-sm text-error">
          No pudimos cargar la solución. Inténtalo otra vez.
        </p>
      )}
      {solucion !== null && (
        <section aria-label="Solución" className="space-y-2">
          <h2 className="font-semibold text-texto">Una solución</h2>
          <Markdown className="min-w-0">{`\`\`\`python\n${solucion.trimEnd()}\n\`\`\``}</Markdown>
        </section>
      )}
    </section>
  )
}
