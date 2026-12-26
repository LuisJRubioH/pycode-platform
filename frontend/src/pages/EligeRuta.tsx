import React, { useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { BookOpen, Sparkles } from 'lucide-react'
import { getRutaActiva, getRutas, setRutaActiva, type RutasRespuesta } from '../services/rutas'
import { useAuthStore } from '../stores/authStore'

const EligeRuta: React.FC = () => {
  const navigate = useNavigate()
  const conSesion = useAuthStore((state) => !!state.accessToken)
  const [datos, setDatos] = useState<RutasRespuesta | null>(null)
  const [actual, setActual] = useState<string | null>(null)
  const [cargando, setCargando] = useState(true)
  const [guardando, setGuardando] = useState<string | null>(null)
  const [error, setError] = useState('')
  // Cambia al pulsar "Reintentar" para volver a pedir las rutas.
  const [intento, setIntento] = useState(0)

  useEffect(() => {
    if (!conSesion) return
    let vigente = true
    Promise.all([getRutas(), getRutaActiva()]).then(([rutas, route]) => {
      if (!vigente) return
      if (rutas) setDatos(rutas)
      else setError('No pudimos cargar las rutas por ahora.')
      setActual(route ?? null)
      setCargando(false)
    })
    return () => {
      vigente = false
    }
  }, [conSesion, intento])

  if (!conSesion) return <Navigate to="/login" replace />

  const elegir = async (slug: string) => {
    setGuardando(slug)
    setError('')
    if (await setRutaActiva(slug)) {
      navigate('/lessons')
      return
    }
    setError('No pudimos guardar tu ruta. Intenta de nuevo.')
    setGuardando(null)
  }

  const reintentar = () => {
    setError('')
    setCargando(true)
    setIntento((n) => n + 1)
  }

  const tituloDe = (slug: string) => datos?.rutas.find((r) => r.slug === slug)?.titulo ?? slug

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-slate-900">¿Qué quieres estudiar?</h1>
        <p className="text-slate-600 mt-2">
          Elige una ruta y verás solo sus lecciones. Puedes cambiarla cuando quieras sin perder tu
          progreso.
        </p>
      </div>

      {error && (
        <div
          role="alert"
          className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700 flex items-center justify-between flex-wrap gap-3"
        >
          <span>{error}</span>
          {!datos && !cargando && (
            <button type="button" onClick={reintentar} className="btn-secondary">
              Reintentar
            </button>
          )}
        </div>
      )}

      {cargando ? (
        <div className="card p-6 text-sm text-slate-500">Cargando rutas...</div>
      ) : (
        <div className="grid md:grid-cols-2 gap-6">
          {datos?.rutas.map((ruta) => (
            <article key={ruta.slug} aria-label={ruta.titulo} className="card p-6 flex flex-col gap-3">
              <div className="flex items-start justify-between flex-wrap gap-2">
                <h2 className="text-xl font-semibold text-slate-900">{ruta.titulo}</h2>
                <div className="flex flex-wrap gap-2">
                  {ruta.slug === actual && (
                    <span className="text-xs font-semibold px-2 py-1 rounded-full bg-emerald-100 text-emerald-700">
                      Ruta actual
                    </span>
                  )}
                  {ruta.slug === datos.sugerida && (
                    <span className="inline-flex items-center gap-1 text-xs font-semibold px-2 py-1 rounded-full bg-amber-100 text-amber-800">
                      <Sparkles className="h-3 w-3" />
                      Sugerida para ti
                    </span>
                  )}
                </div>
              </div>
              <p className="text-sm text-slate-600">{ruta.descripcion}</p>
              <p className="flex items-center gap-2 text-sm text-slate-700">
                <BookOpen className="h-4 w-4 text-slate-400" />
                {ruta.lecciones_total} lecciones
              </p>
              <p className="text-sm text-slate-500">
                {ruta.requiere ? `Requiere: ${tituloDe(ruta.requiere)}` : 'No requiere nada previo'}
              </p>
              <button
                type="button"
                onClick={() => elegir(ruta.slug)}
                disabled={guardando !== null}
                className="btn-primary w-full justify-center mt-auto disabled:opacity-60"
              >
                {guardando === ruta.slug ? 'Guardando...' : `Elegir ${ruta.titulo}`}
              </button>
            </article>
          ))}
        </div>
      )}
    </div>
  )
}

export default EligeRuta
