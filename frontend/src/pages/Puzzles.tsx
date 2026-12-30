import React, { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ArrowRight, BrainCircuit, CheckCircle2 } from 'lucide-react'
import { conDesde } from '../services/volver'
import { api } from '../services/api'
import { getWithWake, WAKING_MESSAGE } from '../services/wake'
import { saveTutorContext } from '../services/tutorContext'
import EloResultModal, { EloAttemptResult } from '../components/EloResultModal'
import PuzzleAttemptsList from '../components/PuzzleAttemptsList'

interface Puzzle {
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
}

const Puzzles: React.FC = () => {
  // Al volver del tutor la URL dice que puzzle estaba abierto.
  const [params] = useSearchParams()
  const pedido = params.get('puzzle')
  const [category, setCategory] = useState<'python' | 'numpy' | 'pandas'>(() => {
    const c = params.get('categoria')
    return c === 'numpy' || c === 'pandas' ? c : 'python'
  })
  const [items, setItems] = useState<Puzzle[]>([])
  const [selected, setSelected] = useState<Puzzle | null>(null)
  const [answer, setAnswer] = useState('')
  const [result, setResult] = useState<EloAttemptResult | null>(null)
  const [loading, setLoading] = useState(true)
  const [sending, setSending] = useState(false)
  const [error, setError] = useState('')
  const [attemptsRefresh, setAttemptsRefresh] = useState(0)
  const [waking, setWaking] = useState(false)

  useEffect(() => {
    const loadPuzzles = async () => {
      setLoading(true)
      setWaking(false)
      setError('')
      try {
        const res = await getWithWake(`/elo/puzzles?category=${category}&limit=60`, { onWaking: () => setWaking(true) })
        if (!res.ok) {
          setError('No se pudieron cargar los puzzles en este momento.')
          setItems([])
          setSelected(null)
          return
        }

        const data = await res.json()
        const loadedItems: Puzzle[] = data.items || []
        setItems(loadedItems)
        setSelected(loadedItems.find((p) => String(p.id) === pedido) || loadedItems[0] || null)
      } catch (loadError) {
        console.error('Error loading puzzles:', loadError)
        setError('Hubo un problema cargando puzzles. Intenta nuevamente.')
      } finally {
        setLoading(false)
        setWaking(false)
      }
    }

    loadPuzzles()
  }, [category, pedido])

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
        setError('No pudimos evaluar tu respuesta. Vuelve a intentarlo.')
        return
      }
      const attemptResult: EloAttemptResult = await res.json()
      setResult(attemptResult)
      // Marcar el puzzle como atacado y, si fue correcto, resuelto.
      // Optimista: evita re-pedir la lista entera al backend.
      setItems((prev) =>
        prev.map((p) =>
          p.id === selected.id
            ? {
                ...p,
                attempted: true,
                solved: p.solved || attemptResult.correct,
              }
            : p
        )
      )
      setSelected((prev) =>
        prev && prev.id === selected.id
          ? { ...prev, attempted: true, solved: prev.solved || attemptResult.correct }
          : prev
      )
      setAttemptsRefresh((n) => n + 1)
    } catch (submitError) {
      console.error('Error submitting attempt:', submitError)
      setError('No pudimos evaluar tu respuesta. Vuelve a intentarlo.')
    } finally {
      setSending(false)
    }
  }

  const goToNext = () => {
    if (!selected) return
    const currentIndex = items.findIndex((p) => p.id === selected.id)
    const ordered = [
      ...items.slice(currentIndex + 1),
      ...items.slice(0, currentIndex),
    ]
    const nextPuzzle = ordered.find((p) => !p.solved) || ordered[0] || null
    setResult(null)
    setAnswer('')
    if (nextPuzzle) setSelected(nextPuzzle)
  }

  const sendToTutor = () => {
    if (!selected) return
    saveTutorContext({
      problem_description: selected.title,
      student_code: selected.code_snippet,
      expected_output: result?.correct_output || '',
      actual_output: answer,
      current_lesson: `puzzle-${selected.topic}`,
      level: selected.difficulty_label.toLowerCase(),
      source: `puzzle:${selected.id}`,
    })
  }

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-slate-900">Puzzles ELO</h1>
        <p className="text-slate-600 mt-2">
          Selecciona un puzzle, responde y sube de rating segun tu resultado.
        </p>
        <div className="flex flex-wrap gap-2 mt-4">
          {(['python', 'numpy', 'pandas'] as const).map((value) => (
            <button
              key={value}
              onClick={() => setCategory(value)}
              className={`px-3 py-1.5 rounded-lg text-sm border transition-colors ${
                category === value
                  ? 'bg-primary-600 text-white border-primary-600'
                  : 'bg-white text-slate-700 border-slate-300 hover:bg-slate-100'
              }`}
            >
              {value.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
          {error}
        </div>
      )}

      <div className="grid lg:grid-cols-[0.95fr,1.3fr] gap-6">
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-slate-900">Lista de puzzles</h2>
            <span className="text-xs text-slate-500">
              {items.filter((p) => p.solved).length}/{items.length} resueltos
            </span>
          </div>

          {loading ? (
            <p className="text-sm text-slate-500">{waking ? WAKING_MESSAGE : 'Cargando puzzles...'}</p>
          ) : items.length === 0 ? (
            <div className="space-y-3">
              <p className="text-sm text-slate-500">No hay puzzles activos en la categoria {category.toUpperCase()}.</p>
              <Link to="/challenges" className="btn-secondary inline-flex">
                Ir a retos
              </Link>
            </div>
          ) : (
            <div className="space-y-3 max-h-[70vh] overflow-auto pr-1">
              {items.map((puzzle) => (
                <button
                  key={puzzle.id}
                  onClick={() => {
                    setSelected(puzzle)
                    setResult(null)
                    setAnswer('')
                  }}
                  className={`w-full text-left rounded-xl border p-4 transition-colors flex items-start gap-3 ${
                    selected?.id === puzzle.id
                      ? 'border-primary-500 bg-primary-50'
                      : puzzle.solved
                      ? 'border-emerald-200 bg-emerald-50/50 hover:border-emerald-300'
                      : 'border-slate-200 bg-white hover:border-slate-300'
                  }`}
                >
                  <span className="mt-0.5 flex-shrink-0" aria-hidden>
                    {puzzle.solved ? (
                      <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                    ) : puzzle.attempted ? (
                      <span className="block w-5 h-5 rounded-full border-2 border-amber-400 bg-amber-50" />
                    ) : (
                      <span className="block w-5 h-5 rounded-full border-2 border-slate-300" />
                    )}
                  </span>
                  <span className="flex-1">
                    <p className="text-sm font-semibold text-slate-900 flex items-center gap-2">
                      {puzzle.title}
                      {puzzle.solved && (
                        <span className="text-[10px] uppercase tracking-wide text-emerald-700 bg-emerald-100 rounded px-1.5 py-0.5">
                          Hecho
                        </span>
                      )}
                    </p>
                    <p className="text-xs text-slate-500 mt-1">
                      {puzzle.topic} · {puzzle.difficulty_label} · ELO {puzzle.elo_rating}
                    </p>
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="card p-6">
          {!selected ? (
            <p className="text-sm text-slate-500">Selecciona un puzzle para comenzar.</p>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center gap-2 text-slate-500">
                <BrainCircuit className="h-4 w-4" />
                <p className="text-sm">
                  {selected.topic} · {selected.difficulty_label} · ELO {selected.elo_rating}
                </p>
              </div>

              <h2 className="text-2xl font-bold text-slate-900">{selected.title}</h2>

              <pre className="bg-slate-950 text-slate-100 text-sm rounded-xl p-4 overflow-auto whitespace-pre-wrap">
                {selected.code_snippet}
              </pre>

              <textarea
                value={answer}
                onChange={(event) => setAnswer(event.target.value)}
                placeholder="Escribe la salida esperada de este fragmento..."
                rows={4}
                className="w-full p-3 border border-slate-300 rounded-lg resize-none focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />

              <div className="flex flex-wrap gap-3">
                <button
                  onClick={submitAttempt}
                  disabled={!answer.trim() || sending}
                  className="btn-primary disabled:opacity-50"
                >
                  {sending ? 'Evaluando...' : 'Evaluar respuesta'}
                </button>
                <Link
                  to={conDesde('/tutor', `/puzzles?puzzle=${selected.id}&categoria=${category}`)}
                  onClick={sendToTutor}
                  onAuxClick={sendToTutor}
                  className="btn-secondary"
                >
                  Revisar con tutor
                  <ArrowRight className="h-4 w-4 ml-2" />
                </Link>
              </div>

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
          nextLabel="Siguiente puzzle"
        />
      )}
    </div>
  )
}

export default Puzzles
