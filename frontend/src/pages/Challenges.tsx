import React, { useEffect, useRef, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { BrainCircuit, Filter, Gauge, ArrowRight, CheckCircle2, TestTube2 } from 'lucide-react'
import { api } from '../services/api'
import { getWithWake, WAKING_MESSAGE } from '../services/wake'
import Markdown from '../components/Markdown'

// El resumen de la tarjeta corta el enunciado a mitad: renderizarlo como
// Markdown dejaria bloques abiertos. Se quitan las marcas y queda texto.
const sinMarcas = (texto: string) => texto.replace(/```\w*|`|\*\*/g, '').replace(/\s+/g, ' ')

interface ChallengeSummary {
  id: number
  title: string
  slug: string
  source: string
  difficulty: string
  topic: string
  prompt_preview: string
  order_index: number
  completed: boolean
  // 1-3 si el reto es un nivel de un problema con progresion; null si es suelto.
  level: number | null
}

interface ChallengeLevel {
  id: number
  level: number
  difficulty: string
  completed: boolean
}

interface ChallengeDetail {
  id: number
  title: string
  slug: string
  source: string
  source_path: string
  difficulty: string
  topic: string
  prompt: string
  starter_code: string
  order_index: number
  level: number | null
  levels: ChallengeLevel[]
}

const difficultyLabel: Record<string, string> = {
  easy: 'Facil',
  medium: 'Medio',
  hard: 'Dificil',
}

const difficultyStyle: Record<string, string> = {
  easy: 'bg-exito-fondo text-exito',
  medium: 'bg-aviso-fondo text-aviso',
  hard: 'bg-error-fondo text-error',
}

const Challenges: React.FC = () => {
  // Al volver del editor la URL dice el reto abierto y el filtro.
  const [params] = useSearchParams()
  const pedido = useRef(params.get('reto'))
  const [filter, setFilter] = useState<'all' | 'easy' | 'medium' | 'hard'>(() => {
    const d = params.get('dificultad')
    return d === 'easy' || d === 'medium' || d === 'hard' ? d : 'all'
  })
  const [search, setSearch] = useState('')
  const [recommendedDifficulty, setRecommendedDifficulty] = useState('easy')
  const [items, setItems] = useState<ChallengeSummary[]>([])
  const [selected, setSelected] = useState<ChallengeDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [waking, setWaking] = useState(false)

  useEffect(() => {
    const loadChallenges = async () => {
      setLoading(true)
      setWaking(false)
      setError('')
      try {
        // /recommended admite como mucho limit=50 (le=50 en el endpoint): con 60
        // devolvia 422 y la pestaña por defecto, "Recomendados", salia en error.
        const query = filter === 'all' ? '/challenges/recommended?limit=50' : `/challenges?difficulty=${filter}&limit=60`
        const listRes = await getWithWake(query, { onWaking: () => setWaking(true) })
        if (!listRes.ok) {
          setItems([])
          setSelected(null)
          throw new Error('No se pudieron cargar los retos')
        }
        const listData = await listRes.json()
        setItems(listData.items || [])
        setRecommendedDifficulty(listData.recommended_difficulty || 'easy')

        const firstItem = listData.items?.[0]
        const abrir = pedido.current ?? firstItem?.id
        if (abrir) {
          const detailRes = await api.get(`/challenges/${abrir}`)
          if (detailRes.ok) {
            setSelected(await detailRes.json())
          }
        } else {
          setSelected(null)
        }
      } catch (error) {
        console.error('Error loading challenges:', error)
        setError('No se pudieron cargar los retos en este momento.')
      } finally {
        setLoading(false)
        setWaking(false)
      }
    }

    loadChallenges()
  }, [filter])

  const filteredItems = items.filter((challenge) => {
    if (!search.trim()) return true
    const term = search.toLowerCase()
    return (
      challenge.title.toLowerCase().includes(term) ||
      challenge.topic.toLowerCase().includes(term) ||
      challenge.source.toLowerCase().includes(term)
    )
  })

  const openChallenge = async (id: number) => {
    const detailRes = await api.get(`/challenges/${id}`)
    if (!detailRes.ok) return
    setSelected(await detailRes.json())
  }

  // El reto viaja en la URL, como el ejercicio de una lección: el editor
  // carga su enunciado y su starter, y el enlace se puede recargar.
  //
  // Va tambien el filtro activo, y no por capricho: con el, el editor
  // reconstruye ESTA misma lista y puede ofrecer Anterior/Siguiente sin que el
  // alumno tenga que volver aqui. Sin el, "siguiente reto" no significaria
  // nada, porque la lista depende de lo que estuviera filtrado.
  const urlEnEditor = (id: number) =>
    `/editor?challenge=${id}${filter === 'all' ? '' : `&dificultad=${filter}`}`

  // El estado de hecho sale de la progresion (retos por niveles) o del listado
  // (retos sueltos). Ya no hay boton para marcarlo: se marca al pasar sus tests.
  const isSelectedCompleted =
    selected?.levels.find((l) => l.id === selected.id)?.completed ??
    items.find((c) => c.id === selected?.id)?.completed ??
    false

  return (
    <div className="space-y-8">
      {error && (
        <div role="alert" className="rounded-xl border border-error bg-error-fondo p-4 text-sm text-error">{error}</div>
      )}

      <div className="flex flex-col lg:flex-row lg:items-end lg:justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-texto">Retos de programacion</h1>
          <p className="text-texto-suave mt-2">
            Retos importados y recomendados segun tu avance. Tu nivel actual apunta a retos{' '}
            <span className="font-semibold">{difficultyLabel[recommendedDifficulty] || recommendedDifficulty}</span>.
          </p>
        </div>

        <div className="flex items-center gap-2 bg-superficie border border-linea rounded-xl p-2">
          <Filter className="h-4 w-4 text-texto-suave" />
          {(['all', 'easy', 'medium', 'hard'] as const).map((value) => (
            <button
              key={value}
              aria-pressed={filter === value}
              onClick={() => {
                pedido.current = null
                setFilter(value)
              }}
              className={`px-3 py-2 rounded-lg text-sm transition-colors ${
                filter === value ? 'bg-principal text-sobre-principal' : 'text-texto-suave hover:bg-superficie-2'
              }`}
            >
              {value === 'all' ? 'Recomendados' : difficultyLabel[value]}
            </button>
          ))}
        </div>
      </div>

      <div className="card p-4">
        <input
          value={search}
          onChange={(event) => setSearch(event.target.value)}
          aria-label="Buscar retos por título o tema"
          placeholder="Buscar por titulo o tema..."
          className="bg-superficie text-texto w-full p-3 border border-borde-control rounded-lg focus:outline-none focus:ring-2 focus:ring-foco focus:border-transparent"
        />
      </div>

      <div className="grid lg:grid-cols-[0.95fr,1.3fr] gap-6">
        <div className="card p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-texto">Banco de retos</h2>
            <div className="flex items-center gap-2 text-xs text-texto-suave">
              <BrainCircuit className="h-4 w-4" />
              <span>{filteredItems.length} disponibles</span>
            </div>
          </div>

          {loading ? (
            <p role="status" className="text-sm text-texto-suave">{waking ? WAKING_MESSAGE : 'Cargando retos...'}</p>
          ) : filteredItems.length === 0 ? (
            <div className="space-y-3">
              <p className="text-sm text-texto-suave">No encontramos retos para ese filtro.</p>
              <Link to="/puzzles" className="btn-secondary inline-flex">
                Ver puzzles ELO
              </Link>
            </div>
          ) : (
            <div className="space-y-3 max-h-[70vh] overflow-auto pr-1">
              {filteredItems.map((challenge) => (
                <button
                  key={challenge.id}
                  onClick={() => openChallenge(challenge.id)}
                  aria-current={selected?.id === challenge.id ? 'true' : undefined}
                  className={`w-full text-left rounded-xl border p-4 outline-offset-[-3px] transition-colors ${
                    selected?.id === challenge.id
                      ? 'border-principal bg-superficie-2'
                      : challenge.completed
                      ? 'border-exito bg-exito-fondo hover:border-borde-control'
                      : 'border-linea bg-superficie hover:border-borde-control'
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-start gap-2 flex-1">
                      <span className="mt-0.5 flex-shrink-0" aria-hidden>
                        {challenge.completed ? (
                          <CheckCircle2 className="h-5 w-5 text-exito" />
                        ) : (
                          <span className="block w-5 h-5 rounded-full border-2 border-borde-control" />
                        )}
                      </span>
                      <div>
                        <p className="text-sm font-semibold text-texto flex items-center gap-2">
                          {challenge.title}
                          {challenge.completed && (
                            <span className="text-[10px] uppercase tracking-wide text-exito bg-exito-fondo rounded px-1.5 py-0.5">
                              Hecho
                            </span>
                          )}
                        </p>
                        <p className="text-xs text-texto-suave mt-1">
                          {challenge.topic}
                          {challenge.level ? <> · Nivel {challenge.level} de 3</> : null}
                        </p>
                      </div>
                    </div>
                    <span className={`text-xs px-2 py-1 rounded-full ${difficultyStyle[challenge.difficulty] || 'bg-superficie-2 text-texto'}`}>
                      {difficultyLabel[challenge.difficulty] || challenge.difficulty}
                    </span>
                  </div>
                  <p className="text-sm text-texto-suave mt-3 line-clamp-3">{sinMarcas(challenge.prompt_preview)}</p>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="card p-6">
          {selected ? (
            <div className="space-y-5">
              <div className="flex flex-wrap items-center gap-3">
                <h2 className="text-2xl font-bold text-texto">{selected.title}</h2>
                <span className={`text-xs px-2 py-1 rounded-full ${difficultyStyle[selected.difficulty] || 'bg-superficie-2 text-texto'}`}>
                  {difficultyLabel[selected.difficulty] || selected.difficulty}
                </span>
              </div>

              <div className="flex flex-wrap gap-4 text-sm text-texto-suave">
                <div className="flex items-center gap-2">
                  <Gauge className="h-4 w-4" />
                  <span>Tema: {selected.topic}</span>
                </div>
              </div>

              {/* Los tres niveles del mismo problema: se sube la exigencia sobre
                  una idea que ya conoces, en vez de repetir el reto. */}
              {selected.levels.length > 1 && (
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-texto-suave mb-2">
                    Progresión de este problema
                  </p>
                  <ol className="flex flex-wrap items-center gap-2">
                    {selected.levels.map((nivel, index) => {
                      const actual = nivel.id === selected.id
                      return (
                        <li key={nivel.id} className="flex items-center gap-2">
                          {index > 0 && <ArrowRight className="h-3.5 w-3.5 text-borde-control" aria-hidden />}
                          <button
                            onClick={() => openChallenge(nivel.id)}
                            disabled={actual}
                            aria-current={actual ? 'step' : undefined}
                            className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-sm transition-colors ${
                              actual
                                ? 'border-principal bg-principal text-sobre-principal'
                                : nivel.completed
                                ? 'border-exito bg-exito-fondo text-exito hover:bg-superficie-2'
                                : 'border-borde-control bg-superficie text-texto hover:bg-superficie-2'
                            }`}
                          >
                            {nivel.completed && <CheckCircle2 className="h-3.5 w-3.5" aria-label="hecho" />}
                            Nivel {nivel.level} · {difficultyLabel[nivel.difficulty] || nivel.difficulty}
                          </button>
                        </li>
                      )
                    })}
                  </ol>
                </div>
              )}

              <Markdown className="prose prose-slate max-w-none">{selected.prompt}</Markdown>

              <div className="bg-fondo border border-linea rounded-xl p-4">
                <p className="text-sm font-medium text-texto flex items-center gap-2">
                  <TestTube2 className="h-4 w-4 text-enlace" />
                  Como se resuelve
                </p>
                <p className="text-sm text-texto-suave mt-1">
                  En el editor, con <strong>Ejecutar tests</strong>. Cuando pasan todos, el reto queda
                  marcado como hecho y suma a tu ELO de retos.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <Link to={urlEnEditor(selected.id)} className="btn-primary">
                  {isSelectedCompleted ? 'Volver a resolverlo' : 'Resolver en el editor'}
                  <ArrowRight className="h-4 w-4 ml-2" />
                </Link>
                {isSelectedCompleted && (
                  <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-exito">
                    <CheckCircle2 className="h-4 w-4" />
                    Resuelto
                  </span>
                )}
              </div>
            </div>
          ) : (
            <p className="text-sm text-texto-suave">Selecciona un reto para ver su detalle.</p>
          )}
        </div>
      </div>

      <p className="text-center text-xs text-texto-suave">
        Algunos temas se inspiran en retosdeprogramacion.com de MoureDev.
      </p>
    </div>
  )
}

export default Challenges
