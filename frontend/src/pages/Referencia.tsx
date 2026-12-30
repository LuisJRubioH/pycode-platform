import { useCallback, useEffect, useRef, useState } from 'react'
import { useParams } from 'react-router-dom'
import { useIrAlAncla } from '../services/useIrAlAncla'
import { api } from '../services/api'
import BuscadorReferencia from '../components/referencia/BuscadorReferencia'
import EntradaReferencia from '../components/referencia/EntradaReferencia'
import PanelReferencia from '../components/referencia/PanelReferencia'
import Texto from '../components/referencia/Texto'
import type { Tema, TemaIndice } from '../components/referencia/tipos'

async function pedir<T>(ruta: string): Promise<T> {
  const res = await api.get(ruta)
  if (!res.ok) throw new Error(`status ${res.status}`)
  return (await res.json()) as T
}

/** Referencia de Python: panel lateral y la entrada elegida. */
export default function Referencia() {
  const { tema, entrada } = useParams()
  const [indice, setIndice] = useState<TemaIndice[] | null>(null)
  const [temas, setTemas] = useState<Record<string, Tema>>({})
  const [error, setError] = useState(false)
  const [consulta, setConsulta] = useState('')
  const [panelAbierto, setPanelAbierto] = useState(false)
  const pedidos = useRef(new Set<string>())

  const cargarIndice = useCallback(() => {
    pedir<TemaIndice[]>('/referencia')
      .then(setIndice)
      .catch(() => setError(true))
  }, [])

  const cargarTema = useCallback((slug: string) => {
    if (pedidos.current.has(slug)) return
    pedidos.current.add(slug)
    pedir<Tema>(`/referencia/${slug}`)
      .then((datos) => setTemas((previos) => ({ ...previos, [slug]: datos })))
      .catch(() => {
        pedidos.current.delete(slug)
        setError(true)
      })
  }, [])

  useEffect(cargarIndice, [cargarIndice])

  const temaIndice = indice?.find((t) => t.tema === tema)
  const existe = !!temaIndice

  useEffect(() => {
    if (tema && existe) cargarTema(tema)
  }, [tema, existe, cargarTema])

  // La firma no viene en el indice: al empezar a buscar se cargan los temas.
  const buscando = consulta.trim() !== ''
  useEffect(() => {
    if (buscando) indice?.forEach((t) => cargarTema(t.tema))
  }, [buscando, indice, cargarTema])

  const inicio = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (entrada) inicio.current?.scrollIntoView?.({ block: 'nearest' })
  }, [tema, entrada])
  // Al volver del editor: hasta el ejemplo del que se salio.
  useIrAlAncla(temas[tema ?? '']?.entradas.find((e) => e.slug === entrada) && indice)

  const reintentar = () => {
    setError(false)
    if (!indice) cargarIndice()
    else if (tema && existe) cargarTema(tema)
  }

  const cerrarPanel = () => {
    setPanelAbierto(false)
    setConsulta('')
  }

  if (!indice) {
    return error ? (
      <div role="alert" className="card space-y-3 p-6">
        <p>No pudimos cargar la documentación.</p>
        <button type="button" onClick={reintentar} className="btn-primary">
          Reintentar
        </button>
      </div>
    ) : (
      <div role="status" className="card p-6 text-sm text-texto-suave">
        Cargando la documentación...
      </div>
    )
  }

  const datos = tema ? temas[tema] : undefined
  const actual = datos?.entradas.find((e) => e.slug === entrada)
  const noExiste = (tema && !temaIndice) || (entrada && datos && !actual)

  return (
    <div ref={inicio} className="flex flex-col gap-4 md:flex-row md:items-start">
      <aside aria-label="Índice de la documentación" className="md:w-72 md:shrink-0">
        <button
          type="button"
          className="btn-secondary w-full md:hidden"
          aria-expanded={panelAbierto}
          aria-controls="panel-referencia"
          onClick={() => setPanelAbierto((v) => !v)}
        >
          {panelAbierto ? 'Cerrar el índice' : 'Abrir el índice'}
        </button>
        <div
          id="panel-referencia"
          className={`card mt-2 p-3 md:mt-0 md:block ${panelAbierto ? 'block' : 'hidden'}`}
        >
          <BuscadorReferencia
            indice={indice}
            temas={temas}
            consulta={consulta}
            onCambio={setConsulta}
            onElegir={cerrarPanel}
          />
          <PanelReferencia
            indice={indice}
            tema={tema}
            entrada={entrada}
            onElegir={cerrarPanel}
          />
        </div>
      </aside>

      <div className="min-w-0 flex-1">
        {error && (
          <div role="alert" className="card mb-4 flex flex-wrap items-center gap-3 p-4">
            <p>No pudimos cargar este tema.</p>
            <button type="button" onClick={reintentar} className="btn-primary">
              Reintentar
            </button>
          </div>
        )}
        {noExiste ? (
          <p role="alert" className="card p-6">
            Esa página de la documentación no existe. Elige un tema en el índice.
          </p>
        ) : actual && datos && temaIndice ? (
          <EntradaReferencia indice={temaIndice} tema={datos} entrada={actual} />
        ) : tema ? (
          datos ? (
            <div className="space-y-3">
              <h1 className="text-2xl font-bold text-texto">{datos.tema.titulo}</h1>
              <Texto>{datos.tema.resumen}</Texto>
              <p className="text-sm text-texto-suave">Elige una entrada en el índice.</p>
            </div>
          ) : (
            !error && (
              <p role="status" className="text-sm text-texto-suave">
                Cargando...
              </p>
            )
          )
        ) : (
          <div className="space-y-3">
            <h1 className="text-3xl font-bold text-texto">Documentación de Python</h1>
            <p className="text-texto-suave">
              Consulta cada estructura con sus métodos, ejemplos y salida. Elige un tema en el
              índice o busca por nombre.
            </p>
          </div>
        )}
      </div>
    </div>
  )
}
