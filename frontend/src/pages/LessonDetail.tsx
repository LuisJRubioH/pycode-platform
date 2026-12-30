import React, { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { ArrowLeft, ArrowRight, BookOpen, CheckCircle2, Clock, Code2 } from 'lucide-react'
import Markdown from '../components/Markdown'
import { LessonIndex, LessonSections } from '../components/LessonContent'
import { partirEnSecciones } from '../components/lessonSecciones'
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
  const navigate = useNavigate()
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
          setError('No pudimos cargar esta leccion.')
          setLesson(null)
          return
        }
        setLesson(await res.json())
      } catch (loadError) {
        console.error('Error loading lesson detail:', loadError)
        setError('No pudimos cargar esta leccion.')
      } finally {
        if (!silencioso) setLoading(false)
      }
    },
    [lessonId],
  )

  useEffect(() => {
    loadLesson()
  }, [loadLesson])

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
          ? (exercise.spec?.pseudocodigo as string) || exercise.description
          : exercise.starter_code || '# Escribe tu solucion aqui\n',
      expected_output: '',
      current_lesson: `lesson-${lesson.id}`,
      level: lesson.difficulty,
      source: `lesson:${lesson.id}:exercise:${exercise.id}`,
      exercise_id: exercise.id,
      track: lesson.track,
    })
  }

  const practiceExercise = (exercise: LessonExercise) => {
    if (!lesson) return
    rememberForTutor(exercise)
    navigate(`/editor?lesson=${lesson.id}&exercise=${exercise.id}`)
  }

  if (loading) {
    return <div className="card p-6 text-sm text-slate-500">Cargando leccion...</div>
  }

  if (error || !lesson) {
    return (
      <div className="space-y-4">
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error || 'Leccion no disponible.'}
        </div>
        <Link to="/lessons" className="btn-secondary inline-flex">
          <ArrowLeft className="h-4 w-4 mr-2" />
          Volver a lecciones
        </Link>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <div className="flex items-center justify-between flex-wrap gap-3">
        <div>
          <p className="text-xs uppercase tracking-wide text-slate-500">{lesson.category}</p>
          <h1 className="text-3xl font-bold text-slate-900">{lesson.title}</h1>
          <p className="text-slate-600 mt-2">{lesson.description}</p>
        </div>
        <div className="text-right">
          <p className="text-xs text-slate-500">Progreso</p>
          <p className="text-2xl font-bold text-primary-700">{lesson.progress}%</p>
          <p className="text-xs text-slate-500 flex items-center justify-end gap-1 mt-1">
            <Clock className="h-3 w-3" />
            {lesson.estimated_duration} min
          </p>
        </div>
      </div>

      <Link to="/lessons" className="btn-secondary inline-flex">
        <ArrowLeft className="h-4 w-4 mr-2" />
        Volver al listado
      </Link>

      {/* Indice a la izquierda en pantallas anchas; en moviles va arriba,
          plegado. La columna de texto sigue centrada con la medida de `prose`
          (~65ch): antes tenia `max-w-none` y se estiraba a 110-120 caracteres. */}
      {/* Sin `items-start`: la columna del indice tiene que estirarse hasta el
          final de la leccion para que su `sticky` tenga recorrido. */}
      <div className="grid gap-6 lg:grid-cols-[15rem,minmax(0,1fr)]">
        <LessonIndex
          entradas={[
            ...partes.secciones.map((s) => ({ id: s.id, titulo: s.titulo })),
            ...(lesson.exercises.length > 0 ? [{ id: 'ejercicios', titulo: 'Ejercicios' }] : []),
          ]}
        />
        <div className="space-y-8 min-w-0">
          <div className="card p-6 sm:p-8">
            <LessonSections intro={partes.intro} secciones={partes.secciones} />
          </div>

          <div id="ejercicios" className="card p-6 space-y-4 scroll-mt-6">
            <h2 className="text-xl font-semibold text-slate-900">Ejercicios de esta leccion</h2>

            {lesson.exercises.length === 0 ? (
              <p className="text-sm text-slate-500">No hay ejercicios asociados todavia.</p>
            ) : (
              <div className="space-y-4">
                {lesson.exercises.map((exercise) => (
                  <div key={exercise.id} className="rounded-xl border border-slate-200 p-4 bg-slate-50">
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <h3 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
                        <BookOpen className="h-4 w-4 text-primary-600" />
                        {exercise.title}
                      </h3>
                      <div className="flex items-center gap-2">
                        {exercise.completed && (
                          <span className="text-[10px] uppercase tracking-wide text-emerald-700 bg-emerald-100 rounded px-1.5 py-0.5 font-semibold inline-flex items-center gap-1">
                            <CheckCircle2 className="h-3 w-3" />
                            Hecho
                          </span>
                        )}
                        <span className="text-xs px-2 py-1 rounded-full bg-primary-100 text-primary-700">
                          {exercise.difficulty} · {exercise.points} pts
                        </span>
                      </div>
                    </div>

                    <p className="text-sm text-slate-600 mt-2">{exercise.description}</p>
                    {/* El enunciado es Markdown, como la leccion: antes salian los
                        backticks y los ** literales. */}
                    <Markdown className="prose prose-sm prose-slate max-w-none mt-2">
                      {exercise.instructions || ''}
                    </Markdown>

                    {exercise.hints?.length > 0 && (
                      <div className="mt-3 text-xs text-slate-500 break-words">
                        Pistas: {exercise.hints.join(' · ')}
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
                          onCompleted={() => loadLesson({ silencioso: true })}
                        />
                        <button
                          onClick={() => {
                            rememberForTutor(exercise)
                            navigate('/tutor')
                          }}
                          className="btn-secondary mt-3"
                        >
                          Revisar con tutor
                          <ArrowRight className="h-4 w-4 ml-2" />
                        </button>
                      </div>
                    ) : (
                      <div className="mt-4 flex flex-wrap gap-3">
                        <button
                          onClick={() => practiceExercise(exercise)}
                          className={exercise.completed ? 'btn-secondary' : 'btn-primary'}
                        >
                          <Code2 className="h-4 w-4 mr-2" />
                          {exercise.completed ? 'Revisar' : 'Practicar en editor'}
                        </button>
                        <button
                          onClick={() => {
                            rememberForTutor(exercise)
                            navigate('/tutor')
                          }}
                          className="btn-secondary"
                        >
                          Revisar con tutor
                          <ArrowRight className="h-4 w-4 ml-2" />
                        </button>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default LessonDetail
