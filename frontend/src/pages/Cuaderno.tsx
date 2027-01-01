import React, { useEffect, useRef, useState } from 'react'
import { useParams } from 'react-router-dom'
import { Download, Play, Plus, RefreshCw, Square } from 'lucide-react'
import AvisoSandbox from '../components/AvisoSandbox'
import { useAvisoSandbox } from '../sandbox/avisos'
import CeldaCuaderno from '../components/cuaderno/CeldaCuaderno'
import {
  aIpynb,
  celdaNueva,
  insertarTras,
  mover,
  type Celda,
  type CuadernoApi,
  type Resultado,
} from '../components/cuaderno/cuaderno'
import { PyodideSandbox } from '../sandbox'
import { api } from '../services/api'
import { isSandboxInterruption } from '../services/codeRunner'

type Resultados = Record<string, Resultado>

const Cuaderno: React.FC = () => {
  const { slug } = useParams()
  const [cuaderno, setCuaderno] = useState<CuadernoApi | null>(null)
  const [error, setError] = useState('')
  const [celdas, setCeldas] = useState<Celda[]>([])
  const [resultados, setResultados] = useState<Resultados>({})
  const [ocupado, setOcupado] = useState(false)
  const avisoSandbox = useAvisoSandbox()
  const [aviso, setAviso] = useState('')
  // Como deshacer lo ultimo que se borro o se restablecio.
  const [deshacer, setDeshacer] = useState<{
    texto: string
    aplicar: (celdas: Celda[]) => Celda[]
  } | null>(null)

  // Ejecutor propio: las variables del cuaderno no se mezclan con las del editor.
  const ejecutor = useRef<PyodideSandbox | null>(null)
  const ejecutadas = useRef(0)
  const hayTrabajo = useRef(false)

  useEffect(() => {
    const sandbox = new PyodideSandbox()
    ejecutor.current = sandbox
    ejecutadas.current = 0
    hayTrabajo.current = false
    let vigente = true
    setCuaderno(null)
    setError('')
    setResultados({})
    setAviso('')
    setDeshacer(null)
    void (async () => {
      try {
        const res = await api.get(`/cuadernos/${slug}`)
        const datos = res.ok ? ((await res.json()) as CuadernoApi) : null
        if (!vigente) return
        if (datos) {
          setCuaderno(datos)
          setCeldas(datos.celdas)
        } else {
          setError(res.status === 404 ? 'Este cuaderno no existe.' : 'No pudimos cargar el cuaderno.')
        }
      } catch {
        if (vigente) setError('No pudimos cargar el cuaderno. Revisa tu conexión.')
      }
    })()
    return () => {
      vigente = false
      sandbox.dispose()
    }
  }, [slug])

  // Mientras el trabajo no se guarde en la cuenta, avisa antes de cerrar.
  useEffect(() => {
    const alSalir = (e: BeforeUnloadEvent) => {
      if (hayTrabajo.current) e.preventDefault()
    }
    window.addEventListener('beforeunload', alSalir)
    return () => window.removeEventListener('beforeunload', alSalir)
  }, [])

  const cambiarCeldas = (cambio: (celdas: Celda[]) => Celda[]) => {
    hayTrabajo.current = true
    setCeldas(cambio)
  }

  const anotar = (id: string, resultado: Resultado) =>
    setResultados((antes) => ({ ...antes, [id]: resultado }))

  /** Ejecuta en orden y se detiene en el primer error, como Jupyter. */
  const ejecutar = async (lista: Celda[], desdeCero = false) => {
    const sandbox = ejecutor.current
    if (!sandbox || ocupado) return
    setOcupado(true)
    setAviso('')
    if (desdeCero) setResultados({})
    let actual = ''
    try {
      if (desdeCero) {
        await sandbox.reiniciarCeldas()
        ejecutadas.current = 0
      }
      for (const celda of lista) {
        if (celda.tipo !== 'codigo') continue
        actual = celda.id
        anotar(celda.id, { estado: 'corriendo' })
        const r = await sandbox.runCell(celda.fuente)
        if (ejecutor.current !== sandbox) return
        ejecutadas.current += 1
        anotar(celda.id, {
          estado: r.ok ? 'bien' : 'error',
          numero: ejecutadas.current,
          // Al sacar las graficas del texto queda su linea vacia al principio.
          texto: [r.images.length ? r.stdout.replace(/^\n+/, '') : r.stdout, r.ok ? r.stderr : '']
            .filter(Boolean)
            .join('\n'),
          valor: r.valor,
          valorHtml: r.valorHtml,
          imagenes: r.images,
          error: r.ok ? undefined : r.stderr || r.error,
        })
        if (!r.ok) return
      }
    } catch (err) {
      if (ejecutor.current !== sandbox) return
      // El trabajador murio (Detener, limite de tiempo o sin conexion): las
      // variables se fueron con el, pero el codigo sigue en pantalla.
      const huboVariables = ejecutadas.current > 0
      if (!isSandboxInterruption(err)) sandbox.dispose()
      ejecutadas.current = 0
      setResultados((antes) =>
        Object.fromEntries(
          Object.entries(antes).map(([id, r]) => [id, { ...r, numero: undefined }]),
        ),
      )
      if (actual) {
        anotar(actual, {
          estado: 'error',
          error: isSandboxInterruption(err)
            ? err.message
            : 'No se pudo preparar Python. Revisa tu conexión y ejecuta la celda otra vez.',
        })
      }
      if (huboVariables) {
        setAviso('Las variables se borraron. Tu código sigue aquí: pulsa «Ejecutar todo» para recuperarlas.')
      }
    } finally {
      if (ejecutor.current === sandbox) setOcupado(false)
    }
  }

  const reiniciar = async () => {
    await ejecutor.current?.reiniciarCeldas()
    ejecutadas.current = 0
    setResultados({})
    setAviso('Variables y resultados borrados. Tu código no cambió.')
  }

  const agregar = (tras: string, tipo: Celda['tipo']) =>
    cambiarCeldas((c) => insertarTras(c, tras, celdaNueva(tipo)))

  const borrar = (celda: Celda) => {
    const anterior = celdas[celdas.findIndex((c) => c.id === celda.id) - 1]?.id
    cambiarCeldas((c) => c.filter((x) => x.id !== celda.id))
    setDeshacer({
      texto: 'Celda borrada.',
      aplicar: (c) =>
        c.some((x) => x.id === anterior) ? insertarTras(c, anterior, celda) : [celda, ...c],
    })
  }

  const cambiarFuente = (id: string, fuente: string) =>
    cambiarCeldas((c) => c.map((x) => (x.id === id ? { ...x, fuente } : x)))

  const restablecer = (celda: Celda) => {
    const inicial = cuaderno?.celdas.find((c) => c.id === celda.id)
    if (!inicial) return
    cambiarFuente(celda.id, inicial.fuente)
    setDeshacer({
      texto: 'Volviste al código inicial.',
      aplicar: (c) => c.map((x) => (x.id === celda.id ? { ...x, fuente: celda.fuente } : x)),
    })
  }

  const descargar = () => {
    if (!cuaderno) return
    const url = URL.createObjectURL(
      new Blob([aIpynb(cuaderno.titulo, cuaderno.resumen, celdas)], {
        type: 'application/x-ipynb+json',
      }),
    )
    const a = document.createElement('a')
    a.href = url
    a.download = `${cuaderno.slug}.ipynb`
    a.click()
    URL.revokeObjectURL(url)
  }

  if (error) {
    return (
      <div role="alert" className="rounded-xl border border-error bg-error-fondo p-4 text-sm text-error">
        {error}
      </div>
    )
  }
  if (!cuaderno) {
    return (
      <div role="status" className="card p-6 text-sm text-texto-suave">
        Cargando cuaderno...
      </div>
    )
  }

  const cuenta = { texto: 0, codigo: 0 }
  const enCurso = ocupado && celdas.find((c) => resultados[c.id]?.estado === 'corriendo')

  return (
    <div className="mx-auto min-w-0 max-w-4xl space-y-4">
      <header>
        <h1 className="text-3xl font-bold text-texto">{cuaderno.titulo}</h1>
        <p className="mt-2 text-texto-suave">{cuaderno.resumen}</p>
      </header>

      <p className="rounded-lg bg-aviso-fondo p-3 text-sm text-aviso">
        Tu trabajo todavía no se guarda en tu cuenta. Descárgalo antes de salir para no perderlo.
      </p>

      <div className="sticky top-0 z-20 flex flex-wrap items-center gap-2 border-b border-linea bg-fondo py-3">
        {ocupado ? (
          <button onClick={() => ejecutor.current?.abortRun()} className="btn-secondary text-sm">
            <Square className="mr-2 h-4 w-4" />
            Detener
          </button>
        ) : (
          <button onClick={() => void ejecutar(celdas, true)} className="btn-primary text-sm">
            <Play className="mr-2 h-4 w-4" />
            Ejecutar todo
          </button>
        )}
        <button onClick={() => void reiniciar()} disabled={ocupado} className="btn-secondary text-sm">
          <RefreshCw className="mr-2 h-4 w-4" />
          Reiniciar
        </button>
        <button onClick={descargar} className="btn-secondary text-sm">
          <Download className="mr-2 h-4 w-4" />
          Descargar
        </button>
        <p role="status" className="text-sm text-texto-suave">
          {enCurso ? !avisoSandbox && 'Ejecutando...' : aviso}
        </p>
        {enCurso && <AvisoSandbox consejo="o pulsa Detener y vuelve a ejecutar" />}
        {deshacer && (
          <p className="flex items-center gap-2 text-sm text-texto-suave">
            {deshacer.texto}
            <button
              onClick={() => {
                cambiarCeldas(deshacer.aplicar)
                setDeshacer(null)
              }}
              disabled={ocupado}
              className="font-medium text-enlace underline"
            >
              Deshacer
            </button>
          </p>
        )}
      </div>

      <p className="text-xs text-texto-suave">
        Mayús + Enter ejecuta la celda. Dentro del código, Ctrl + M hace que Tab pase al siguiente
        control.
      </p>

      {celdas.map((celda, i) => {
        const numero = ++cuenta[celda.tipo]
        const inicial = cuaderno.celdas.find((c) => c.id === celda.id)
        return (
          <div key={celda.id} className="min-w-0">
            <CeldaCuaderno
              celda={celda}
              numero={numero}
              resultado={resultados[celda.id]}
              ocupado={ocupado}
              modificada={!!inicial && inicial.fuente !== celda.fuente}
              esPrimera={i === 0}
              esUltima={i === celdas.length - 1}
              onCambio={(fuente) => cambiarFuente(celda.id, fuente)}
              onEjecutar={() => void ejecutar([celda])}
              onRestablecer={() => restablecer(celda)}
              onMover={(salto) => cambiarCeldas((c) => mover(c, celda.id, salto))}
              onBorrar={() => borrar(celda)}
            />
            <div className="mt-2 flex justify-center gap-4">
              {(['codigo', 'texto'] as const).map((tipo) => (
                <button
                  key={tipo}
                  onClick={() => agregar(celda.id, tipo)}
                  disabled={ocupado}
                  aria-label={`Agregar ${tipo === 'codigo' ? 'código' : 'texto'} debajo de ${
                    celda.tipo === 'codigo' ? 'Código' : 'Texto'
                  } ${numero}`}
                  className="inline-flex items-center gap-1 rounded px-2 py-1 text-xs text-texto-suave hover:bg-superficie-2 hover:text-texto disabled:opacity-50"
                >
                  <Plus className="h-3 w-3" />
                  {tipo === 'codigo' ? 'Código' : 'Texto'}
                </button>
              ))}
            </div>
          </div>
        )
      })}
    </div>
  )
}

export default Cuaderno
