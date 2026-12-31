import React, { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Briefcase, ArrowRight } from 'lucide-react'
import { conDesde } from '../services/volver'
import { api } from '../services/api'
import { saveTutorContext } from '../services/tutorContext'
import EloResultModal, { EloAttemptResult } from '../components/EloResultModal'
import ListaPistas from '../components/ListaPistas'
import PuzzleAttemptsList from '../components/PuzzleAttemptsList'
import VerSolucion from '../components/VerSolucion'
import { pedirSolucion } from '../services/solucion'

interface InterviewPuzzle {
  id: number
  title: string
  category: string
  topic: string
  code_snippet: string
  difficulty_label: string
  elo_rating: number
  solve_rate: number
  attempted: boolean
  solved: boolean
  revealed: boolean
}

const InterviewProblems: React.FC = () => {
  // Al volver del tutor la URL dice que problema estaba abierto.
  const pedido = useSearchParams()[0].get('problema')
  const [items, setItems] = useState<InterviewPuzzle[]>([])
  const [selected, setSelected] = useState<InterviewPuzzle | null>(null)
  const [answer, setAnswer] = useState('')
  const [result, setResult] = useState<EloAttemptResult | null>(null)
  const [pistas, setPistas] = useState<Record<number, string[]>>({})
  const [loading, setLoading] = useState(true)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const [attemptsRefresh, setAttemptsRefresh] = useState(0)

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      setError('')
      try {
        const res = await api.get('/elo/interview-problems?limit=40')
        if (!res.ok) {
          if (res.status === 401) {
            setError('Tu sesión expiró. Inicia sesión para cargar ejercicios de entrevista.')
          } else if (res.status === 404) {
            setError('El endpoint de entrevista aún no está activo en backend. Reinicia el backend.')
          } else {
            setError('No pudimos cargar los ejercicios de entrevista técnica.')
          }
          setItems([])
          setSelected(null)
          return
        }
        const data = await res.json()
        const loaded: InterviewPuzzle[] = data.items || []
        setItems(loaded)
        setSelected(loaded.find((p) => String(p.id) === pedido) || loaded[0] || null)
      } catch (loadError) {
        console.error('Error loading interview problems:', loadError)
        setError('Hubo un problema de conexión al cargar esta sección.')
      } finally {
        setLoading(false)
      }
    }

    load()
  }, [pedido])

  const marcar = (id: number, cambio: (p: InterviewPuzzle) => InterviewPuzzle) => {
    setItems((prev) => prev.map((p) => (p.id === id ? cambio(p) : p)))
    setSelected((prev) => (prev && prev.id === id ? cambio(prev) : prev))
  }

  const marcarSolucionVista = (id: number) => {
    marcar(id, (p) => ({ ...p, attempted: true, revealed: p.revealed || !p.solved }))
    setAttemptsRefresh((n) => n + 1)
  }

  const revelarDesdeResultado = async () => {
    if (!selected) return
    const datos = await pedirSolucion(selected.id)
    if (!datos) {
      setResult(null)
      setError('No pudimos cargar la solución. Vuelve a intentarlo.')
      return
    }
    setResult((prev) =>
      prev && {
        ...prev,
        correct_output: datos.correct_output,
        explanation: datos.explanation,
      }
    )
    marcarSolucionVista(selected.id)
  }

  const submitAttempt = async () => {
    if (!selected || !answer.trim()) return
    setSending(true)
    setResult(null)

    try {
      const res = await api.post('/elo/attempt', {
        puzzle_id: selected.id,
        user_answer: answer.trim(),
      })
      if (!res.ok) {
        setError('No se pudo evaluar tu intento. Intenta nuevamente.')
        return
      }
      const attemptResult: EloAttemptResult = await res.json()
      setResult(attemptResult)
      marcar(selected.id, (p) => ({
        ...p,
        attempted: true,
        solved: p.solved || (attemptResult.correct && !p.revealed),
        revealed: p.revealed || attemptResult.revealed,
      }))
      setAttemptsRefresh((n) => n + 1)
    } catch (submitError) {
      console.error('Error evaluating interview attempt:', submitError)
      setError('No se pudo evaluar tu intento. Intenta nuevamente.')
    } finally {
      setSending(false)
    }
  }

  const goToNext = () => {
    if (!selected) return
    const currentIndex = items.findIndex((p) => p.id === selected.id)
    const nextItem =
      items[currentIndex + 1] ||
      items.find((p) => p.id !== selected.id) ||
      null
    setResult(null)
    setAnswer('')
    if (nextItem) setSelected(nextItem)
  }

  const reviewWithTutor = () => {
    if (!selected) return
    saveTutorContext({
      problem_description: `[Entrevista técnica] ${selected.title}`,
      student_code: selected.code_snippet,
      actual_output: answer,
      expected_output: result?.correct_output || '',
      current_lesson: `interview-${selected.topic}`,
      level: 'interview',
      source: `interview:${selected.id}`,
    })
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-texto">Problemas de Entrevista Técnica</h1>
        <p className="text-texto-suave mt-2">
          Sección separada para practicar patrones de entrevista. El ELO cuenta en tu primer intento de cada problema.
        </p>
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-error bg-error-fondo p-4 text-sm text-error">
          {error}
        </div>
      )}

      <div className="grid lg:grid-cols-[0.95fr,1.3fr] gap-6">
        <div className="card min-w-0 p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-texto">Banco entrevista</h2>
            <span className="text-xs text-texto-suave">{items.length} disponibles</span>
          </div>

          {loading ? (
            <p role="status" className="text-sm text-texto-suave">Cargando ejercicios...</p>
          ) : items.length === 0 ? (
            <p className="text-sm text-texto-suave">Aún no hay ejercicios de entrevista disponibles.</p>
          ) : (
            <div className="space-y-3 max-h-[70vh] overflow-auto pr-1">
              {items.map((item) => (
                <button
                  key={item.id}
                  aria-current={selected?.id === item.id ? 'true' : undefined}
                  onClick={() => {
                    setSelected(item)
                    setAnswer('')
                    setResult(null)
                  }}
                  className={`w-full text-left rounded-xl border p-4 outline-offset-[-3px] transition-colors ${
                    selected?.id === item.id
                      ? 'border-principal bg-superficie-2'
                      : 'border-linea bg-superficie hover:border-borde-control'
                  }`}
                >
                  <p className="text-sm font-semibold text-texto">{item.title}</p>
                  <p className="text-xs text-texto-suave mt-1">
                    {item.topic} · {item.difficulty_label} · ELO {item.elo_rating}
                  </p>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="card min-w-0 p-6">
          {!selected ? (
            <p className="text-sm text-texto-suave">Selecciona un ejercicio para comenzar.</p>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center gap-2 text-texto-suave">
                <Briefcase className="h-4 w-4" />
                <p className="text-sm">
                  Entrevista · {selected.topic} · ELO {selected.elo_rating}
                </p>
              </div>

              <h2 className="text-2xl font-bold text-texto">{selected.title}</h2>

              <pre className="bg-tablero text-texto-tablero text-sm rounded-xl p-4 overflow-auto whitespace-pre-wrap">
                {selected.code_snippet}
              </pre>

              <textarea
                value={answer}
                onChange={(event) => setAnswer(event.target.value)}
                aria-label="Tu respuesta: salida esperada"
                placeholder="Escribe la salida que esperas para este caso..."
                rows={4}
                className="bg-superficie text-texto w-full p-3 border border-borde-control rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-foco focus:border-transparent"
              />

              {!selected.solved && !selected.revealed && (
                <ListaPistas pistas={pistas[selected.id]} />
              )}

              <div className="flex flex-wrap gap-3">
                <button
                  onClick={submitAttempt}
                  disabled={!answer.trim() || sending}
                  className="btn-primary disabled:opacity-50"
                >
                  {sending ? 'Evaluando...' : 'Evaluar con ELO'}
                </button>
                <Link
                  to={conDesde('/tutor', `/interview?problema=${selected.id}`)}
                  onClick={reviewWithTutor}
                  onAuxClick={reviewWithTutor}
                  className="btn-secondary"
                >
                  Revisar con tutor
                  <ArrowRight className="h-4 w-4 ml-2" />
                </Link>
              </div>

              <VerSolucion
                key={selected.id}
                puzzleId={selected.id}
                intentado={selected.attempted}
                cerrado={selected.solved || selected.revealed}
                onRevealed={() => marcarSolucionVista(selected.id)}
              />

              <PuzzleAttemptsList
                puzzleId={selected.id}
                refreshKey={attemptsRefresh}
              />
            </div>
          )}
        </div>
      </div>

      {result && (
        <EloResultModal
          result={result}
          onClose={() => setResult(null)}
          onNext={goToNext}
          nextLabel="Siguiente ejercicio"
          onReveal={revelarDesdeResultado}
          pistas={selected ? pistas[selected.id]?.length ?? 0 : 0}
          onPista={() => {
            if (!selected) return
            const n = (pistas[selected.id]?.length ?? 0) + 1
            setPistas({ ...pistas, [selected.id]: result.hints.slice(0, n) })
          }}
        />
      )}
    </div>
  )
}

export default InterviewProblems
