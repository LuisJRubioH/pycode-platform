import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircle2, ChevronDown, ChevronRight, Circle, CircleDot } from 'lucide-react'
import type { Ruta } from '../../services/rutas'
import { cursos, plano, type LeccionResumen } from './datos'

interface Props {
  rutas: Ruta[]
  /** Lecciones de las rutas ya cargadas. */
  porRuta: Record<string, LeccionResumen[]>
  activa: string | null
  leccion?: number
  onAbrirRuta: (slug: string) => void
  onBuscar: () => void
  onElegir: () => void
}

const BOTON =
  'flex w-full items-center gap-2 rounded px-2 py-2 text-left hover:bg-superficie-2 focus-visible:outline focus-visible:outline-2 focus-visible:outline-principal'

const ESTADO = {
  completed: { Icono: CheckCircle2, clase: 'text-exito', texto: 'Hecha' },
  in_progress: { Icono: CircleDot, clase: 'text-aviso', texto: 'En curso' },
  not_started: { Icono: Circle, clase: 'text-texto-suave', texto: 'Pendiente' },
}

/** Buscador y arbol ruta > curso > leccion. */
export default function PanelRutas({
  rutas,
  porRuta,
  activa,
  leccion,
  onAbrirRuta,
  onBuscar,
  onElegir,
}: Props) {
  const [consulta, setConsulta] = useState('')
  // `ruta` para una ruta y `ruta/track` para un curso.
  const [abiertos, setAbiertos] = useState<Set<string>>(new Set())

  // Se abre donde esta la leccion; si no hay, la ruta activa y su curso pendiente.
  const donde = rutas.find((r) => porRuta[r.slug]?.some((l) => l.id === leccion))
  const inicial = donde?.slug ?? (leccion === undefined ? activa : null)
  const cargada = inicial ? porRuta[inicial] : undefined
  useEffect(() => {
    const ruta = rutas.find((r) => r.slug === inicial)
    if (!ruta || !cargada) return
    const lista = cursos(ruta, cargada)
    const curso =
      lista.find((c) => c.lecciones.some((l) => l.id === leccion)) ??
      lista.find((c) => !c.opcional && c.lecciones.some((l) => l.status !== 'completed'))
    setAbiertos((previos) => {
      const nuevos = new Set(previos).add(ruta.slug)
      if (curso) nuevos.add(`${ruta.slug}/${curso.clave}`)
      return nuevos
    })
  }, [rutas, inicial, cargada, leccion])

  const alternar = (clave: string) =>
    setAbiertos((previos) => {
      const nuevos = new Set(previos)
      if (!nuevos.delete(clave)) nuevos.add(clave)
      return nuevos
    })

  const flecha = (abierto: boolean) => {
    const Icono = abierto ? ChevronDown : ChevronRight
    return <Icono aria-hidden="true" className="h-4 w-4 shrink-0 text-enlace" />
  }

  const enlace = (l: LeccionResumen, detalle?: string) => {
    const { Icono, clase, texto } = ESTADO[l.status] ?? ESTADO.not_started
    const actual = l.id === leccion
    return (
      <li key={l.id}>
        <Link
          to={`/lessons/${l.id}`}
          aria-current={actual ? 'page' : undefined}
          onClick={() => {
            setConsulta('')
            onElegir()
          }}
          className={`flex gap-2 rounded px-2 py-1.5 ${
            actual ? 'bg-info-fondo font-semibold text-info' : 'text-texto hover:bg-superficie-2'
          }`}
        >
          <Icono aria-label={texto} role="img" className={`mt-0.5 h-4 w-4 shrink-0 ${clase}`} />
          <span className="min-w-0 break-words">
            {l.title}
            {detalle && <span className="block text-xs text-texto-suave">{detalle}</span>}
          </span>
        </Link>
      </li>
    )
  }

  const buscado = plano(consulta.trim())
  const vistas = new Set<number>()
  const resultados = !buscado
    ? []
    : rutas.flatMap((r) =>
        (porRuta[r.slug] ?? [])
          .filter((l) => plano(`${l.title} ${l.description}`).includes(buscado))
          .filter((l) => !vistas.has(l.id) && vistas.add(l.id))
          .map((l) => ({ leccion: l, ruta: r.titulo }))
      )

  return (
    <>
      <label htmlFor="buscar-leccion" className="mb-1 block text-xs font-semibold text-texto-suave">
        Buscar lección
      </label>
      <input
        id="buscar-leccion"
        type="search"
        value={consulta}
        onChange={(e) => {
          setConsulta(e.target.value)
          if (e.target.value.trim()) onBuscar()
        }}
        placeholder="listas, traza, pandas…"
        className="mb-3 w-full rounded-lg border border-borde-control bg-superficie px-3 py-2 text-sm text-texto"
      />
      {buscado ? (
        <>
          <p role="status" className="text-xs text-texto-suave">
            {resultados.length === 0
              ? 'Sin resultados.'
              : `${resultados.length} resultado${resultados.length === 1 ? '' : 's'}`}
          </p>
          <ul aria-label="Resultados" className="mt-1 text-sm">
            {resultados.map((r) => enlace(r.leccion, r.ruta))}
          </ul>
        </>
      ) : (
        <ul className="space-y-1 text-sm">
          {rutas.map((r) => (
            <li key={r.slug}>
              <button
                type="button"
                className={`${BOTON} font-semibold text-texto`}
                aria-expanded={abiertos.has(r.slug)}
                onClick={() => {
                  onAbrirRuta(r.slug)
                  alternar(r.slug)
                }}
              >
                {flecha(abiertos.has(r.slug))}
                <span className="min-w-0 flex-1">{r.titulo}</span>
                <span className="text-xs font-normal text-texto-suave">
                  {r.lecciones_completadas}/{r.lecciones_total}
                </span>
              </button>
              {abiertos.has(r.slug) && (
                <ul className="ml-4 border-l-2 border-info pl-2">
                  {!porRuta[r.slug] && (
                    <li className="px-2 py-1.5 text-texto-suave">Cargando...</li>
                  )}
                  {cursos(r, porRuta[r.slug] ?? []).map((c, _, lista) => {
                    // Con un solo curso, sobra un nivel: van las lecciones.
                    if (lista.length === 1) return c.lecciones.map((l) => enlace(l))
                    const clave = `${r.slug}/${c.clave}`
                    const hechas = c.lecciones.filter((l) => l.status === 'completed').length
                    return (
                      <li key={clave}>
                        <button
                          type="button"
                          className={`${BOTON} font-medium text-texto`}
                          aria-expanded={abiertos.has(clave)}
                          onClick={() => alternar(clave)}
                        >
                          {flecha(abiertos.has(clave))}
                          <span className="min-w-0 flex-1">
                            {c.titulo}
                            {c.opcional && (
                              <span className="font-normal text-texto-suave"> (opcional)</span>
                            )}
                          </span>
                          <span className="text-xs font-normal text-texto-suave">
                            {hechas}/{c.lecciones.length}
                          </span>
                        </button>
                        {abiertos.has(clave) && (
                          <ul className="pb-1 pl-4">{c.lecciones.map((l) => enlace(l))}</ul>
                        )}
                      </li>
                    )
                  })}
                </ul>
              )}
            </li>
          ))}
        </ul>
      )}
    </>
  )
}
