import React, { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ArrowRight, BrainCircuit, CheckCircle2 } from 'lucide-react'
import { conDesde } from '../services/volver'
import { api } from '../services/api'
import { getWithWake, WAKING_MESSAGE } from '../services/wake'
import { saveTutorContext } from '../services/tutorContext'
import EloResultModal, { EloAttemptResult } from '../components/EloResultModal'
import ListaPistas from '../components/ListaPistas'
import PuzzleAttemptsList from '../components/PuzzleAttemptsList'
import VerSolucion from '../components/VerSolucion'
import { pedirSolucion } from '../services/solucion'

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
  revealed: boolean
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
  const [pistas, setPistas] = useState<Record<number, string[]>>({})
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

  const marcar = (id: number, cambio: (p: Puzzle) => Puzzle) => {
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
        setError('No pudimos evaluar tu respuesta. Vuelve a intentarlo.')
        return
      }
      const attemptResult: EloAttemptResult = await res.json()
      setResult(attemptResult)
      // Marcar el puzzle como atacado y, si fue correcto, resuelto.
      // Optimista: evita re-pedir la lista entera al backend.
      marcar(selected.id, (p) => ({
        ...p,
        attempted: true,
        solved: p.solved || (attemptResult.correct && !p.revealed),
        revealed: p.revealed || attemptResult.revealed,
      }))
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
        <h1 className="text-3xl font-bold text-texto">Puzzles ELO</h1>
        <p className="text-texto-suave mt-2">
          Selecciona un puzzle, responde y sube de rating según tu resultado.
        </p>
        <div className="flex flex-wrap gap-2 mt-4">
          {(['python', 'numpy', 'pandas'] as const).map((value) => (
            <button
              key={value}
              aria-pressed={category === value}
              onClick={() => setCategory(value)}
              className={`px-3 py-1.5 rounded-lg text-sm border transition-colors ${
                category === value
                  ? 'bg-principal text-sobre-principal border-principal'
                  : 'bg-superficie text-texto border-borde-control hover:bg-superficie-2'
              }`}
            >
              {value.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div role="alert" className="rounded-xl border border-error bg-error-fondo p-4 text-sm text-error">
          {error}
        </div>
      )}

      <div className="grid lg:grid-cols-[0.95fr,1.3fr] gap-6">
        <div className="card min-w-0 p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-texto">Lista de puzzles</h2>
            <span className="text-xs text-texto-suave">
              {items.filter((p) => p.solved).length}/{items.length} resueltos
            </span>
          </div>

          {loading ? (
            <p role="status" className="text-sm text-texto-suave">{waking ? WAKING_MESSAGE : 'Cargando puzzles...'}</p>
          ) : items.length === 0 ? (
            <div className="space-y-3">
              <p className="text-sm text-texto-suave">No hay puzzles activos en la categoría {category.toUpperCase()}.</p>
              <Link to="/challenges" className="btn-secondary inline-flex">
                Ir a retos
              </Link>
            </div>
          ) : (
            <div className="space-y-3 max-h-[70vh] overflow-auto pr-1">
              {items.map((puzzle) => (
                <button
                  key={puzzle.id}
                  aria-current={selected?.id === puzzle.id ? 'true' : undefined}
                  onClick={() => {
                    setSelected(puzzle)
                    setResult(null)
                    setAnswer('')
                  }}
                  className={`w-full text-left rounded-xl border p-4 outline-offset-[-3px] transition-colors flex items-start gap-3 ${
                    selected?.id === puzzle.id
                      ? 'border-principal bg-superficie-2'
                      : puzzle.solved
                      ? 'border-exito bg-exito-fondo hover:border-borde-control'
                      : 'border-linea bg-superficie hover:border-borde-control'
                  }`}
                >
                  <span className="mt-0.5 flex-shrink-0" aria-hidden>
                    {puzzle.solved ? (
                      <CheckCircle2 className="h-5 w-5 text-exito" />
                    ) : puzzle.attempted ? (
                      <span className="block w-5 h-5 rounded-full border-2 border-aviso bg-aviso-fondo" />
                    ) : (
                      <span className="block w-5 h-5 rounded-full border-2 border-borde-control" />
                    )}
                  </span>
                  <span className="flex-1">
                    <p className="text-sm font-semibold text-texto flex items-center gap-2">
                      {puzzle.title}
                      {puzzle.solved && (
                        <span className="text-[10px] uppercase tracking-wide text-exito bg-exito-fondo rounded px-1.5 py-0.5">
                          Hecho
                        </span>
                      )}
                    </p>
                    <p className="text-xs text-texto-suave mt-1">
                      {puzzle.topic} · {puzzle.difficulty_label} · ELO {puzzle.elo_rating}
                      {puzzle.attempted && !puzzle.solved && ' · Intentado'}
                    </p>
                  </span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="card min-w-0 p-6">
          {!selected ? (
            <p className="text-sm text-texto-suave">Selecciona un puzzle para comenzar.</p>
          ) : (
            <div className="space-y-4">
              <div className="flex items-center gap-2 text-texto-suave">
                <BrainCircuit className="h-4 w-4" />
                <p className="text-sm">
                  {selected.topic} · {selected.difficulty_label} · ELO {selected.elo_rating}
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
                placeholder="Escribe la salida esperada de este fragmento..."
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
          nextLabel="Siguiente puzzle"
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

export default Puzzles
