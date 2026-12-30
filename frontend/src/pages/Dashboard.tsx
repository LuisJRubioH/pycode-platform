import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { BookOpen, Code2, MessageSquare, Trophy, Flame, Target, TrendingUp, Award, BrainCircuit, CheckCircle2, Lock, Download } from 'lucide-react'
import toast from 'react-hot-toast'
import { api } from '../services/api'
import { getRutas, useRutaActiva, type RutasRespuesta } from '../services/rutas'
import { useAuthStore } from '../stores/authStore'
import ELODashboard from '../components/ELODashboard'
import EloTracks from '../components/EloTracks'
import CodeQualityPanel from '../components/CodeQualityPanel'

interface Stats {
  total_lessons: number
  completed_lessons: number
  total_score: number
  total_submissions: number
  streak_days: number
  level: string
  xp_points: number
}

interface Activity {
  type: string
  title: string
  lesson_title: string
  result: string
  created_at: string
}

interface Lesson {
  id: number
  title: string
  progress: number
  status: string
  track: string
}

// En curso primero; despues las no empezadas en el orden de la ruta. Los
// modulos opcionales van al final si ya hay avance en uno obligatorio (abrir
// una leccion sin resolver nada no cuenta, como en la ruta sugerida).
function proximasLecciones(lessons: Lesson[], opcionales: Set<string>): Lesson[] {
  const conAvance = lessons.some(
    (l) => (l.progress > 0 || l.status === 'completed') && !opcionales.has(l.track)
  )
  const prioridad = (l: Lesson) => {
    if (l.status === 'in_progress') return 0
    return conAvance && opcionales.has(l.track) ? 2 : 1
  }
  return lessons
    .filter((l) => l.status !== 'completed')
    .sort((a, b) => prioridad(a) - prioridad(b))
    .slice(0, 3)
}

function tracksOpcionales(rutas: RutasRespuesta | null, activa: string | null): Set<string> {
  const delaRuta = rutas?.rutas.filter((r) => !activa || r.slug === activa) ?? []
  return new Set(
    delaRuta.flatMap((r) => r.tracks.filter((t) => t.opcional).map((t) => t.track))
  )
}

interface TrackStatus {
  track: string
  title: string
  lessons_total: number
  lessons_completed: number
  exercises_total: number
  exercises_completed: number
  capstone_slug: string | null
  capstone_title: string | null
  capstone_status: string | null
  capstone_tests_passed: number | null
  capstone_tests_total: number | null
  certificate_unlocked: boolean
}

const Dashboard: React.FC = () => {
  const { user } = useAuthStore()
  const [statsData, setStatsData] = useState<Stats | null>(null)
  const [recentActivity, setRecentActivity] = useState<Activity[]>([])
  const [nextLessons, setNextLessons] = useState<Lesson[]>([])
  const [tracks, setTracks] = useState<TrackStatus[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [downloadingTrack, setDownloadingTrack] = useState<string | null>(null)
  const route = useRutaActiva()
  const [routeTitle, setRouteTitle] = useState('')
  // Los 7 tracks: se piden solo si el usuario quiere verlos.
  const [allTracks, setAllTracks] = useState<TrackStatus[] | null>(null)
  const [showAllTracks, setShowAllTracks] = useState(false)

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, activityRes, lessonsRes, tracksRes, rutas] = await Promise.all([
          api.get('/progress/stats'),
          api.get('/progress/recent-activity'),
          api.get(route ? `/lessons?route=${route}` : '/lessons'),
          api.get(route ? `/progress/track-status?route=${route}` : '/progress/track-status'),
          getRutas(),
        ])
        setRouteTitle(rutas?.rutas.find((r) => r.slug === route)?.titulo ?? '')

        if (statsRes.ok) {
          setStatsData(await statsRes.json())
        }
        if (activityRes.ok) {
          setRecentActivity(await activityRes.json())
        }
        if (lessonsRes.ok) {
          const data = await lessonsRes.json()
          const lessons: Lesson[] = route ? data.lessons : data
          setNextLessons(proximasLecciones(lessons, tracksOpcionales(rutas, route)))
        }
        if (tracksRes.ok) {
          setTracks(await tracksRes.json())
        }
      } catch (error) {
        console.error('Error fetching dashboard data:', error)
      } finally {
        setIsLoading(false)
      }
    }

    fetchData()
  }, [route])

  const toggleAllTracks = async () => {
    if (!showAllTracks && !allTracks) {
      try {
        const res = await api.get('/progress/track-status')
        if (!res.ok) throw new Error('track-status')
        setAllTracks(await res.json())
      } catch {
        toast.error('No se pudieron cargar todos los tracks')
        return
      }
    }
    setShowAllTracks(!showAllTracks)
  }

  const visibleTracks = showAllTracks && allTracks ? allTracks : tracks

  const handleDownloadCertificate = async (track: string) => {
    setDownloadingTrack(track)
    try {
      const res = await api.get(`/certificates/${track}/download`)
      if (!res.ok) {
        toast.error('No se pudo generar el certificado. ¿Aprobaste el capstone?')
        return
      }
      const blob = await res.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `certificado-pycode-${track}.pdf`
      document.body.appendChild(a)
      a.click()
      a.remove()
      window.URL.revokeObjectURL(url)
      toast.success('Certificado descargado')
    } catch {
      toast.error('Error al descargar el certificado')
    } finally {
      setDownloadingTrack(null)
    }
  }

  const stats = [
    { label: 'Días de racha', value: statsData?.streak_days?.toString() || '0', icon: Flame, color: 'text-aviso' },
    { label: 'Ejercicios', value: statsData?.total_submissions?.toString() || '0', icon: Code2, color: 'text-enlace' },
    { label: 'Lecciones', value: statsData?.completed_lessons?.toString() || '0', icon: BookOpen, color: 'text-exito' },
    { label: 'XP Total', value: statsData?.xp_points?.toString() || '0', icon: Trophy, color: 'text-aviso' },
  ]

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString()
  }

  if (isLoading) {
    return <div className="p-8 text-center text-texto-suave">Cargando tu progreso...</div>
  }

  return (
    <div className="space-y-8">
      {route && (
        <p className="text-sm text-texto-suave">
          Ruta: <span className="font-semibold text-texto">{routeTitle || route}</span>
          {' · '}
          <Link to="/elige-ruta" className="text-enlace hover:text-enlace font-medium">
            Cambiar
          </Link>
        </p>
      )}

      {/* Header */}
      <div className="flex justify-between items-center flex-wrap gap-4">
        <div>
          <h1 className="text-3xl font-bold text-texto">Dashboard</h1>
          <p className="text-texto-suave mt-1">Bienvenido de vuelta{user?.username ? ` ${user.username}` : ''}, ¡sigue aprendiendo!</p>
        </div>
        <div className="flex gap-3">
          <Link to="/editor?desde=%2Fdashboard" className="btn-primary">
            <Code2 className="h-4 w-4 mr-2" />
            Abrir Editor
          </Link>
          <Link to="/tutor?desde=%2Fdashboard" className="btn-secondary">
            <MessageSquare className="h-4 w-4 mr-2" />
            Tutor IA
          </Link>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {stats.map((stat) => (
          <div key={stat.label} className="card p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-texto-suave">{stat.label}</p>
                <p className="text-2xl font-bold text-texto">{stat.value}</p>
              </div>
              <stat.icon className={`h-8 w-8 ${stat.color}`} />
            </div>
          </div>
        ))}
      </div>

      <div className="grid md:grid-cols-2 gap-8">
        {/* Recent Activity */}
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-texto">Actividad Reciente</h2>
            <TrendingUp className="h-5 w-5 text-texto-suave" />
          </div>
          <div className="space-y-4">
            {recentActivity.length === 0 ? (
              <p className="text-sm text-texto-suave py-4 text-center">Aún no hay actividad. ¡Empieza tu primera lección!</p>
            ) : (
              recentActivity.map((activity, index) => (
                <div key={index} className="flex items-center justify-between py-3 border-b border-linea last:border-0">
                  <div className="flex items-center gap-3">
                    <div className={`w-2 h-2 rounded-full ${
                      activity.result === 'success' ? 'bg-exito' : 'bg-principal'
                    }`} />
                    <div>
                      <p className="text-sm font-medium text-texto">{activity.title}</p>
                      <p className="text-xs text-texto-suave">{formatDate(activity.created_at)}</p>
                    </div>
                  </div>
                  <span className={`text-xs px-2 py-1 rounded-full ${
                    activity.result === 'success' 
                      ? 'bg-exito-fondo text-exito' 
                      : 'bg-superficie-2 text-enlace'
                  }`}>
                    {activity.result === 'success' ? 'Completado' : 'Intentado'}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Next Lessons */}
        <div className="card p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-texto">Próximas Lecciones</h2>
            <Target className="h-5 w-5 text-texto-suave" />
          </div>
          <div className="space-y-4">
            {nextLessons.length === 0 ? (
              <p className="text-sm text-texto-suave py-4 text-center">¡Genial! Has completado todo por ahora.</p>
            ) : (
              nextLessons.map((lesson, index) => (
                <div key={index} className="py-3 border-b border-linea last:border-0">
                  <div className="flex items-center justify-between mb-2">
                    <p className="text-sm font-medium text-texto">{lesson.title}</p>
                    <Award className="h-4 w-4 text-texto-suave" />
                  </div>
                  <div className="w-full bg-superficie-2 rounded-full h-2">
                    <div 
                      className="bg-principal h-2 rounded-full transition-all"
                      style={{ width: `${lesson.progress}%` }}
                    />
                  </div>
                  <p className="text-xs text-texto-suave mt-1">
                    {lesson.progress}% completado
                  </p>
                </div>
              ))
            )}
          </div>
          <Link to="/lessons?desde=%2Fdashboard" className="block text-center text-enlace hover:text-enlace text-sm mt-4">
            Ver todas las lecciones →
          </Link>
        </div>
      </div>

      {visibleTracks.length > 0 && (
        <section className="space-y-4">
          <div className="flex items-end justify-between flex-wrap gap-2">
            <div>
              <h2 className="text-2xl font-bold text-texto">Tu Track</h2>
              <p className="text-texto-suave">Progreso global y estado del capstone que desbloquea el certificado.</p>
            </div>
            {route && (
              <button
                type="button"
                onClick={toggleAllTracks}
                className="text-sm font-medium text-enlace hover:text-enlace"
              >
                {showAllTracks ? 'Ver solo mi ruta' : 'Ver todos los tracks'}
              </button>
            )}
          </div>
          <div className="grid md:grid-cols-2 gap-4">
            {visibleTracks.map((track) => {
              const lessonsPct = track.lessons_total
                ? Math.round((track.lessons_completed / track.lessons_total) * 100)
                : 0
              const exercisesPct = track.exercises_total
                ? Math.round((track.exercises_completed / track.exercises_total) * 100)
                : 0
              return (
                <article key={track.track} className="card p-6 space-y-4 min-w-0">
                  <div className="flex items-start justify-between flex-wrap gap-2">
                    <h3 className="text-lg font-semibold text-texto">{track.title}</h3>
                    {track.certificate_unlocked ? (
                      <span className="inline-flex items-center gap-1 text-xs font-bold px-2 py-1 rounded-full bg-exito-fondo text-exito">
                        <CheckCircle2 className="h-3 w-3" />
                        Certificado desbloqueado
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-xs font-medium px-2 py-1 rounded-full bg-superficie-2 text-texto-suave">
                        <Lock className="h-3 w-3" />
                        Certificado bloqueado
                      </span>
                    )}
                  </div>

                  <div className="space-y-2">
                    <div>
                      <div className="flex justify-between text-xs text-texto-suave mb-1">
                        <span>Lecciones</span>
                        <span>{track.lessons_completed}/{track.lessons_total}</span>
                      </div>
                      <div className="w-full h-1.5 bg-superficie-2 rounded-full overflow-hidden">
                        <div className="h-1.5 bg-principal transition-all" style={{ width: `${lessonsPct}%` }} />
                      </div>
                    </div>
                    <div>
                      <div className="flex justify-between text-xs text-texto-suave mb-1">
                        <span>Ejercicios</span>
                        <span>{track.exercises_completed}/{track.exercises_total}</span>
                      </div>
                      <div className="w-full h-1.5 bg-superficie-2 rounded-full overflow-hidden">
                        <div className="h-1.5 bg-exito transition-all" style={{ width: `${exercisesPct}%` }} />
                      </div>
                    </div>
                  </div>

                  {track.capstone_slug && (
                    <div className="border-t border-linea pt-3 flex items-center justify-between flex-wrap gap-2">
                      <div className="min-w-0">
                        <p className="text-xs text-texto-suave uppercase tracking-wide">Capstone</p>
                        <p className="text-sm font-medium text-texto truncate">{track.capstone_title}</p>
                        {track.capstone_status && (
                          <p className={`text-xs ${
                            track.capstone_status === 'passed' ? 'text-exito' : 'text-error'
                          }`}>
                            {track.capstone_status === 'passed' ? 'Aprobado' : 'En progreso'} ·{' '}
                            {track.capstone_tests_passed}/{track.capstone_tests_total} tests
                          </p>
                        )}
                      </div>
                      <Link
                        to={`/capstones/${track.capstone_slug}?desde=%2Fdashboard`}
                        className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg bg-aviso hover:underline text-superficie text-sm font-medium"
                      >
                        <Trophy className="h-3.5 w-3.5" />
                        {track.capstone_status === 'passed' ? 'Ver capstone' : 'Ir al capstone'}
                      </Link>
                    </div>
                  )}

                  {track.certificate_unlocked && (
                    <button
                      type="button"
                      onClick={() => handleDownloadCertificate(track.track)}
                      disabled={downloadingTrack === track.track}
                      className="w-full inline-flex items-center justify-center gap-2 px-3 py-2 rounded-lg bg-exito hover:underline disabled:opacity-60 text-superficie text-sm font-semibold"
                    >
                      <Download className="h-4 w-4" />
                      {downloadingTrack === track.track
                        ? 'Generando…'
                        : 'Descargar certificado'}
                    </button>
                  )}
                </article>
              )
            })}
          </div>
        </section>
      )}

      <section className="space-y-4">
        <div>
          <h2 className="text-2xl font-bold text-texto">Motor ELO</h2>
          <p className="text-texto-suave">Cada actividad y categoría mide su propio rating, rango y racha.</p>
        </div>
        <EloTracks />
        <ELODashboard />
      </section>

      <section className="space-y-4">
        <div>
          <h2 className="text-2xl font-bold text-texto">Calidad de código</h2>
          <p className="text-texto-suave">Tu progreso en lógica y calidad del código a medida que avanzas.</p>
        </div>
        <CodeQualityPanel />
      </section>

      {/* Quick Actions */}
      <div className="card p-6">
        <h2 className="text-lg font-semibold text-texto mb-4">Acciones Rápidas</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Link to="/lessons?desde=%2Fdashboard" className="p-4 bg-fondo rounded-lg hover:bg-superficie-2 transition-colors text-center">
            <BookOpen className="h-6 w-6 mx-auto mb-2 text-enlace" />
            <p className="text-sm font-medium text-texto">Continuar Lección</p>
          </Link>
          <Link to="/editor?desde=%2Fdashboard" className="p-4 bg-fondo rounded-lg hover:bg-superficie-2 transition-colors text-center">
            <Code2 className="h-6 w-6 mx-auto mb-2 text-exito" />
            <p className="text-sm font-medium text-texto">Practicar Código</p>
          </Link>
          <Link to="/tutor?desde=%2Fdashboard" className="p-4 bg-fondo rounded-lg hover:bg-superficie-2 transition-colors text-center">
            <MessageSquare className="h-6 w-6 mx-auto mb-2 text-info" />
            <p className="text-sm font-medium text-texto">Preguntar al Tutor</p>
          </Link>
          <Link to="/puzzles?desde=%2Fdashboard" className="p-4 bg-fondo rounded-lg hover:bg-superficie-2 transition-colors text-center">
            <BrainCircuit className="h-6 w-6 mx-auto mb-2 text-aviso" />
            <p className="text-sm font-medium text-texto">Puzzles ELO</p>
          </Link>
          <Link to="/interview?desde=%2Fdashboard" className="p-4 bg-fondo rounded-lg hover:bg-superficie-2 transition-colors text-center">
            <Award className="h-6 w-6 mx-auto mb-2 text-info" />
            <p className="text-sm font-medium text-texto">Entrevista</p>
          </Link>
        </div>
      </div>
    </div>
  )
}

export default Dashboard
