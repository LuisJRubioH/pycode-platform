import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { cursos, siguiente, type LeccionResumen } from '../components/rutas/datos'
import { api } from '../services/api'
import { getRutas, useRutaActiva, type Ruta } from '../services/rutas'

const ESTADO = { not_started: 'Pendiente', in_progress: 'En curso', completed: 'Hecho' }

/** Resumen de la ruta activa: avance y por donde seguir. */
export default function Lessons() {
  const route = useRutaActiva()
  const [items, setItems] = useState<LeccionResumen[]>([])
  const [previas, setPrevias] = useState<LeccionResumen[]>([])
  const [ruta, setRuta] = useState<Ruta | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      setError('')
      try {
        const [res, rutas] = await Promise.all([
          api.get(route ? `/lessons?route=${route}` : '/lessons'),
          route ? getRutas() : null,
        ])
        if (!res.ok) {
          setError('No pudimos cargar las lecciones por ahora.')
          setItems([])
          return
        }
        const data = await res.json()
        if (route) {
          setItems(data.lessons || [])
          setPrevias(data.antes_de_empezar || [])
          setRuta(rutas?.rutas.find((r) => r.slug === route) ?? null)
        } else {
          setItems((data as LeccionResumen[]) || [])
        }
      } catch (loadError) {
        console.error('Error loading lessons:', loadError)
        setError('No pudimos cargar las lecciones por ahora.')
      } finally {
        setLoading(false)
      }
    }

    load()
  }, [route])

  const completed = items.filter((item) => item.status === 'completed').length
  const percent = items.length ? Math.round((completed / items.length) * 100) : 0
  const proxima = siguiente(
    ruta
      ? cursos(ruta, items)
      : [{ clave: 'todas', titulo: '', opcional: false, lecciones: items }]
  )

  return (
    <div className="max-w-3xl space-y-6">
      <div className="flex items-start justify-between flex-wrap gap-4">
        <div className="min-w-0">
          <h1 className="text-3xl font-bold text-texto">
            {ruta ? `Ruta: ${ruta.titulo}` : 'Rutas'}
          </h1>
          <p className="text-texto-suave mt-2">
            {ruta ? ruta.descripcion : 'Elige una lección en el índice o búscala por nombre.'}
          </p>
        </div>
        {route && (
          <Link to="/elige-ruta" className="btn-secondary">
            Cambiar ruta
          </Link>
        )}
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-error bg-error-fondo p-4 text-sm text-error">
          {error}
        </div>
      )}

      {loading ? (
        <p role="status" className="text-sm text-texto-suave">
          Cargando lecciones...
        </p>
      ) : (
        !error && (
          <>
            <div className="space-y-2">
              <div className="flex items-center gap-3">
                <div className="flex-1 bg-superficie-2 rounded-full h-3">
                  <div
                    className="bg-principal h-3 rounded-full transition-all"
                    style={{ width: `${percent}%` }}
                  />
                </div>
                <span className="text-sm font-semibold text-texto">{percent}%</span>
              </div>
              <p className="text-sm text-texto-suave">
                Has completado {completed} de {items.length} lecciones.
              </p>
            </div>

            {proxima ? (
              <section aria-label="Sigue con" className="card p-5 space-y-2">
                <p className="text-sm text-texto-suave">Sigue con</p>
                <h2 className="text-xl font-semibold text-texto">{proxima.title}</h2>
                <p className="text-sm text-texto-suave">{proxima.description}</p>
                <p className="text-sm text-texto-suave">{proxima.estimated_duration} min</p>
                <Link to={`/lessons/${proxima.id}`} className="btn-primary inline-flex">
                  {proxima.status === 'in_progress' ? 'Continuar' : 'Comenzar'}
                </Link>
              </section>
            ) : (
              items.length > 0 && (
                <p className="text-texto">Completaste todas las lecciones de esta ruta.</p>
              )
            )}
          </>
        )
      )}

      {previas.length > 0 && (
        <section aria-labelledby="antes-de-empezar" className="rounded-xl border border-aviso bg-aviso-fondo p-4">
          <h2 id="antes-de-empezar" className="text-lg font-semibold text-texto">
            Antes de empezar
          </h2>
          <p className="text-sm text-texto-suave mt-1">
            Esta ruta se apoya en estas lecciones. Repásalas si lo necesitas; no es obligatorio.
          </p>
          <ul className="mt-3 space-y-2">
            {previas.map((lesson) => (
              <li key={lesson.id} className="flex items-center justify-between flex-wrap gap-2">
                <Link to={`/lessons/${lesson.id}`} className="text-sm font-medium text-enlace">
                  {lesson.title}
                </Link>
                <span
                  className={`text-xs rounded-full px-2 py-1 ${
                    lesson.status === 'completed' ? 'bg-exito-fondo text-exito' : 'bg-superficie text-texto-suave'
                  }`}
                >
                  {ESTADO[lesson.status]}
                </span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  )
}
