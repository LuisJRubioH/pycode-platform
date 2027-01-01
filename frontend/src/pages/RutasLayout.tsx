import { useCallback, useEffect, useRef, useState } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import PanelRutas from '../components/rutas/PanelRutas'
import type { LeccionResumen } from '../components/rutas/datos'
import type { ContextoRutas } from '../components/rutas/contexto'
import { api } from '../services/api'
import { getRutaActiva, getRutas, olvidarRutas, type Ruta } from '../services/rutas'
import { useAuthStore } from '../stores/authStore'

/** Rutas y lecciones: el panel a la izquierda y la pagina a la derecha. */
export default function RutasLayout() {
  // Sin sesion no hay panel: la pagina de la derecha decide que hacer.
  const conSesion = useAuthStore((s) => !!s.accessToken)
  return conSesion ? <ConPanel /> : <Outlet />
}

function ConPanel() {
  const { pathname } = useLocation()
  const leccion = Number(pathname.split('/')[2]) || undefined
  const [rutas, setRutas] = useState<Ruta[] | null>(null)
  const [activa, setActiva] = useState<string | null>(null)
  const [porRuta, setPorRuta] = useState<Record<string, LeccionResumen[]>>({})
  const [error, setError] = useState(false)
  const [panelAbierto, setPanelAbierto] = useState(false)
  const pedidas = useRef(new Set<string>())

  const cargarRuta = useCallback(async (slug: string) => {
    if (pedidas.current.has(slug)) return
    pedidas.current.add(slug)
    try {
      const res = await api.get(`/lessons?route=${slug}`)
      const datos = res.ok ? await res.json() : null
      if (!Array.isArray(datos?.lessons)) throw new Error('respuesta inesperada')
      setPorRuta((previas) => ({ ...previas, [slug]: datos.lessons }))
    } catch {
      pedidas.current.delete(slug)
      setError(true)
    }
  }, [])

  const cargar = useCallback(async () => {
    setError(false)
    const [lista, actual] = await Promise.all([getRutas(), getRutaActiva()])
    if (!lista) return setError(true)
    setRutas(lista.rutas)
    setActiva(actual ?? null)
  }, [])

  // Al cambiar de pagina se refrescan los estados de lo ya cargado.
  const refrescar = useCallback(() => {
    const abiertas = [...pedidas.current]
    pedidas.current.clear()
    abiertas.forEach(cargarRuta)
    void getRutas().then((lista) => lista && setRutas(lista.rutas))
  }, [cargarRuta])

  const primera = useRef(true)
  useEffect(() => {
    if (primera.current) {
      primera.current = false
      void cargar()
    } else refrescar()
  }, [pathname, cargar, refrescar])

  useEffect(() => {
    if (activa) void cargarRuta(activa)
  }, [activa, cargarRuta])

  // Una leccion de otra ruta: se busca en las demas.
  const falta =
    leccion !== undefined &&
    (!activa || porRuta[activa] !== undefined) &&
    !Object.values(porRuta).some((l) => l.some((x) => x.id === leccion))
  useEffect(() => {
    if (falta) rutas?.forEach((r) => void cargarRuta(r.slug))
  }, [falta, rutas, cargarRuta])

  const contexto: ContextoRutas = {
    rutas: rutas ?? [],
    porRuta,
    refrescar: () => {
      olvidarRutas()
      refrescar()
    },
  }

  return (
    <div className="flex flex-col gap-4 md:flex-row md:items-start">
      <aside aria-label="Índice de rutas" className="md:w-72 md:shrink-0">
        <button
          type="button"
          className="btn-secondary w-full md:hidden"
          aria-expanded={panelAbierto}
          aria-controls="panel-rutas"
          onClick={() => setPanelAbierto((v) => !v)}
        >
          {panelAbierto ? 'Cerrar el índice' : 'Abrir el índice'}
        </button>
        <div
          id="panel-rutas"
          className={`card mt-2 p-3 md:mt-0 md:block ${panelAbierto ? 'block' : 'hidden'}`}
        >
          {error && (
            <div role="alert" className="mb-3 space-y-2 text-sm">
              <p>No pudimos cargar las rutas.</p>
              <button type="button" onClick={() => void cargar()} className="btn-secondary">
                Volver a intentar
              </button>
            </div>
          )}
          {rutas ? (
            <PanelRutas
              rutas={rutas}
              porRuta={porRuta}
              activa={activa}
              leccion={leccion}
              onAbrirRuta={(slug) => void cargarRuta(slug)}
              onBuscar={() => rutas.forEach((r) => void cargarRuta(r.slug))}
              onElegir={() => setPanelAbierto(false)}
            />
          ) : (
            !error && (
              <p role="status" className="text-sm text-texto-suave">
                Cargando el índice...
              </p>
            )
          )}
        </div>
      </aside>

      <div className="min-w-0 flex-1">
        <Outlet context={contexto} />
      </div>
    </div>
  )
}
