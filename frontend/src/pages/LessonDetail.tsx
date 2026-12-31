import React, { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useOutletContext, useParams, useSearchParams } from 'react-router-dom'
import { ArrowLeft, ArrowRight, BookOpen, CheckCircle2, Clock, Code2 } from 'lucide-react'
import Markdown from '../components/Markdown'
import TextoConCodigo from '../components/TextoConCodigo'
import { esDiagrama, textoDeDiagrama } from '../components/track0/diagrama'
import type { ContextoRutas } from '../components/rutas/contexto'
import { cursos } from '../components/rutas/datos'
import { LessonIndex, LessonSections } from '../components/LessonContent'
import { partirEnSecciones } from '../components/lessonSecciones'
import { useIrAlAncla } from '../services/useIrAlAncla'
import { conDesde, leerDesde } from '../services/volver'
import { api } from '../services/api'
import { saveTutorContext } from '../services/tutorContext'
import ExerciseRunner from '../components/track0/ExerciseRunner'

interface LessonExercise {
  id: number
  lesson_id: number
  title: string
  description: string
  instructions: string
  starter_code: string
  difficulty: string
  points: number
  order: number
  hints: string[]
  completed: boolean
  // "code" = se practica en el editor con Pyodide. Los tipos de Track 0
  // (trace_table, predict_output, mcq...) se resuelven aqui mismo y los
  // corrige el backend.
  exercise_type?: string
  spec?: Record<string, unknown> | null
}

interface LessonDetailPayload {
  id: number
  title: string
  description: string
  content: string
  difficulty: string
  category: string
  track?: string
  estimated_duration: number
  prerequisites: number[]
  exercises: LessonExercise[]
  progress: number
  status: string
}

const LessonDetail: React.FC = () => {
  const { lessonId } = useParams()
  const [params] = useSearchParams()
  const desde = leerDesde(params)?.ruta ?? null
  // Lo da el panel de rutas; sin el (pruebas sueltas) no hay miga ni vecinas.
  const panel = useOutletContext<ContextoRutas | undefined>()
  const [lesson, setLesson] = useState<LessonDetailPayload | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // Secciones `##` del contenido: alimentan el indice con anclas y los bloques
  // de Objetivo / Errores comunes / Resumen.
  const partes = useMemo(() => partirEnSecciones(lesson?.content || ''), [lesson?.content])

  // Fuera del efecto porque tambien se recarga al aprobar un ejercicio de
  // Track 0: el badge "Hecho" y la barra de progreso salen de esta respuesta.
  const loadLesson = useCallback(
    async ({ silencioso = false }: { silencioso?: boolean } = {}) => {
      if (!lessonId) return
      if (!silencioso) setLoading(true)
      setError('')
      try {
        const res = await api.get(`/lessons/${lessonId}`)
        if (!res.ok) {
          setError('No pudimos cargar esta lección.')
          setLesson(null)
          return
        }
        setLesson(await res.json())
      } catch (loadError) {
        console.error('Error loading lesson detail:', loadError)
        setError('No pudimos cargar esta lección.')
      } finally {
        if (!silencioso) setLoading(false)
      }
    },
    [lessonId],
  )

  useEffect(() => {
    loadLesson()
  }, [loadLesson])

  // Al volver del editor: hasta el ejemplo o el ejercicio del que se salio.
  useIrAlAncla(!loading && lesson?.id)

  // Guarda el contexto que consume la página del tutor. El editor ya no lo
  // necesita: recibe la lección y el ejercicio activo por la URL.
  const rememberForTutor = (exercise: LessonExercise) => {
    if (!lesson) return
    saveTutorContext({
      problem_description: `${lesson.title}\n\nEjercicio: ${exercise.title}\n${exercise.instructions}`,
      // En Track 0 no hay codigo: lo que el alumno tiene delante es el
      // pseudocodigo del enunciado, y eso es lo que el tutor debe leer.
      student_code:
        exercise.exercise_type && exercise.exercise_type !== 'code'
          ? (exercise.spec?.pseudocodigo as string) ||
            (esDiagrama(exercise.spec?.diagrama)
              ? textoDeDiagrama(exercise.spec.diagrama)
              : exercise.description)
          : exercise.starter_code || '# Escribe tu solución aquí\n',
      expected_output: '',
      current_lesson: `lesson-${lesson.id}`,
      level: lesson.difficulty,
      source: `lesson:${lesson.id}:exercise:${exercise.id}`,
      exercise_id: exercise.id,
      track: lesson.track,
    })
  }

  if (loading) {
    return <div className="card p-6 text-sm text-texto-suave">Cargando lección...</div>
  }

  if (error || !lesson) {
    return (
      <div className="space-y-4">
        <div className="rounded-xl border border-error bg-error-fondo p-4 text-sm text-error">
          {error || 'Lección no disponible.'}
        </div>
        <Link to="/lessons" className="btn-secondary inline-flex">
          <ArrowLeft className="h-4 w-4 mr-2" />
          Volver a rutas
        </Link>
      </div>
    )
  }

  const ruta = panel?.rutas.find((r) => panel.porRuta[r.slug]?.some((l) => l.id === lesson.id))
  const enOrden = ruta
    ? cursos(ruta, panel?.porRuta[ruta.slug] ?? []).flatMap((c) => c.lecciones)
    : []
  const n = enOrden.findIndex((l) => l.id === lesson.id)
  const anterior = n > 0 ? enOrden[n - 1] : undefined
  const despues = n >= 0 ? enOrden[n + 1] : undefined

  return (
    <div className="space-y-8">
      <nav aria-label="Ubicación" className="text-sm text-texto-suave">
        <Link to="/lessons" className="hover:text-texto">
          Rutas
        </Link>
        {ruta && <> › {ruta.titulo}</>} › <span className="text-texto">{lesson.title}</span>
      </nav>
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div className="min-w-0 sm:flex-1">
          <p className="text-xs uppercase tracking-wide text-texto-suave">{lesson.category}</p>
          <h1 className="text-3xl font-bold text-texto">{lesson.title}</h1>
          <p className="text-texto-suave mt-2">{lesson.description}</p>
        </div>
        <div className="text-right">
          <p className="text-xs text-texto-suave">Progreso</p>
          <p className="text-2xl font-bold text-enlace">{lesson.progress}%</p>
          <p className="text-xs text-texto-suave flex items-center justify-end gap-1 mt-1">
            <Clock className="h-3 w-3" />
            {lesson.estimated_duration} min
          </p>
        </div>
      </div>

      {/* Indice a la izquierda en pantallas anchas; en moviles va arriba,
          plegado. La columna de texto sigue centrada con la medida de `prose`
          (~65ch): antes tenia `max-w-none` y se estiraba a 110-120 caracteres. */}
      {/* Sin `items-start`: la columna del indice tiene que estirarse hasta el
          final de la leccion para que su `sticky` tenga recorrido. */}
      <div className="grid gap-6 2xl:grid-cols-[minmax(0,1fr),15rem]">
        <div className="2xl:order-last">
        <LessonIndex
          entradas={[
            ...partes.secciones.map((s) => ({ id: s.id, titulo: s.titulo })),
            ...(lesson.exercises.length > 0 ? [{ id: 'ejercicios', titulo: 'Ejercicios' }] : []),
          ]}
        />
        </div>
        <div className="space-y-8 min-w-0">
          <div className="card p-6 sm:p-8">
            <LessonSections leccionId={lesson.id} intro={partes.intro} secciones={partes.secciones} />
          </div>

          <div id="ejercicios" className="card p-6 space-y-4 scroll-mt-6">
            <h2 className="text-xl font-semibold text-texto">Ejercicios de esta lección</h2>

            {lesson.exercises.length === 0 ? (
              <p className="text-sm text-texto-suave">No hay ejercicios asociados todavía.</p>
            ) : (
              <div className="space-y-4">
                {lesson.exercises.map((exercise) => (
                  <div
                    key={exercise.id}
                    id={`ejercicio-${exercise.id}`}
                    className="scroll-mt-6 rounded-xl border border-linea p-4 bg-fondo">
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <h3 className="text-lg font-semibold text-texto flex items-center gap-2">
                        <BookOpen className="h-4 w-4 text-enlace" />
                        {exercise.title}
                      </h3>
                      <div className="flex items-center gap-2">
                        {exercise.completed && (
                          <span className="text-[10px] uppercase tracking-wide text-exito bg-exito-fondo rounded px-1.5 py-0.5 font-semibold inline-flex items-center gap-1">
                            <CheckCircle2 className="h-3 w-3" />
                            Hecho
                          </span>
                        )}
                        <span className="text-xs px-2 py-1 rounded-full bg-superficie-2 text-enlace">
                          {exercise.difficulty} · {exercise.points} pts
                        </span>
                      </div>
                    </div>

                    <p className="text-sm text-texto-suave mt-2">{exercise.description}</p>
                    {/* El enunciado es Markdown, como la leccion: antes salian los
                        backticks y los ** literales. */}
                    <Markdown className="prose prose-sm prose-slate max-w-none mt-2">
                      {exercise.instructions || ''}
                    </Markdown>

                    {exercise.hints?.length > 0 && (
                      <div className="mt-3 text-xs text-texto-suave break-words">
                        Pistas: <TextoConCodigo>{exercise.hints.join(' · ')}</TextoConCodigo>
                      </div>
                    )}

                    {exercise.exercise_type && exercise.exercise_type !== 'code' ? (
                      /* Track 0: el pseudocodigo no se ejecuta, asi que el
                         ejercicio se resuelve aqui y lo corrige el backend. */
                      <div>
                        <ExerciseRunner
                          exerciseId={exercise.id}
                          exerciseType={exercise.exercise_type}
                          spec={exercise.spec ?? null}
                          completed={exercise.completed}
                          onCompleted={() => {
                            void loadLesson({ silencioso: true })
                            panel?.refrescar()
                          }}
                        />
                        <Link
                          to={conDesde(
                            '/tutor',
                            `${conDesde(`/lessons/${lesson.id}`, desde)}#ejercicio-${exercise.id}`
                          )}
                          onClick={() => rememberForTutor(exercise)}
                          onAuxClick={() => rememberForTutor(exercise)}
                          className="btn-secondary mt-3"
                        >
                          Revisar con tutor
                          <ArrowRight className="h-4 w-4 ml-2" />
                        </Link>
                      </div>
                    ) : (
                      <div className="mt-4 flex flex-wrap gap-3">
                        <Link
                          to={conDesde(`/editor?lesson=${lesson.id}&exercise=${exercise.id}`, desde)}
                          // Tambien con el clic de la rueda, que abre otra pestana.
                          onClick={() => rememberForTutor(exercise)}
                          onAuxClick={() => rememberForTutor(exercise)}
                          className={exercise.completed ? 'btn-secondary' : 'btn-primary'}
                        >
                          <Code2 className="h-4 w-4 mr-2" />
                          {exercise.completed ? 'Revisar' : 'Practicar en editor'}
                        </Link>
                        <Link
                          to={conDesde(
                            '/tutor',
                            `${conDesde(`/lessons/${lesson.id}`, desde)}#ejercicio-${exercise.id}`
                          )}
                          onClick={() => rememberForTutor(exercise)}
                          onAuxClick={() => rememberForTutor(exercise)}
                          className="btn-secondary"
                        >
                          Revisar con tutor
                          <ArrowRight className="h-4 w-4 ml-2" />
                        </Link>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>

          {(anterior || despues) && (
            <nav aria-label="Otras lecciones" className="flex justify-between gap-3">
              {anterior ? (
                <Link to={`/lessons/${anterior.id}`} title={anterior.title} className="btn-secondary">
                  <ArrowLeft className="h-4 w-4 mr-2" aria-hidden="true" />
                  Anterior
                </Link>
              ) : (
                <span />
              )}
              {despues && (
                <Link to={`/lessons/${despues.id}`} title={despues.title} className="btn-primary">
                  Siguiente
                  <ArrowRight className="h-4 w-4 ml-2" aria-hidden="true" />
                </Link>
              )}
            </nav>
          )}
        </div>
      </div>
    </div>
  )
}

export default LessonDetail
