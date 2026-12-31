import React, { useEffect, useRef, useState } from 'react'
import { CheckCircle2, XCircle, Sparkles, ArrowRight } from 'lucide-react'
import ListaPistas from './ListaPistas'
import { colorRango } from './colorRango'
import TextoConCodigo from './TextoConCodigo'

export interface EloAttemptResult {
  correct: boolean
  /** null mientras queden intentos. */
  correct_output: string | null
  explanation: string | null
  mismatch: string | null
  hints: string[]
  revealed: boolean
  attempts_left: number
  /** false: este intento no movió el ELO. */
  counted: boolean
  user_elo_before: number
  user_elo_after: number
  elo_delta_user: number
  puzzle_elo_before: number
  puzzle_elo_after: number
  rank_before: string
  rank_after: string
  rank_changed: boolean
  rank_color: string
  expected_probability: number
  win_probability_label: string
}

interface EloResultModalProps {
  result: EloAttemptResult
  onClose: () => void
  onNext?: () => void
  nextLabel?: string
  /** Presente mientras queden intentos. */
  onReveal?: () => void
  /** Pistas ya pedidas en este puzzle; las guarda la pagina. */
  pistas: number
  onPista: () => void
}

const EloResultModal: React.FC<EloResultModalProps> = ({
  result,
  onClose,
  onNext,
  nextLabel = 'Siguiente puzzle',
  onReveal,
  pistas,
  onPista,
}) => {
  const abierto = !result.correct && !result.correct_output
  const [displayElo, setDisplayElo] = useState(result.user_elo_before)

  useEffect(() => {
    const start = result.user_elo_before
    const target = result.user_elo_after
    const diff = target - start
    if (diff === 0) {
      setDisplayElo(target)
      return
    }

    const steps = 30
    let step = 0
    const timer = window.setInterval(() => {
      step += 1
      setDisplayElo(Math.round(start + (diff * step) / steps))
      if (step >= steps) {
        window.clearInterval(timer)
        setDisplayElo(target)
      }
    }, 20)

    return () => window.clearInterval(timer)
  }, [result.user_elo_before, result.user_elo_after])

  const panel = useRef<HTMLDivElement>(null)

  // Dialogo modal: el foco entra, no sale con Tab y vuelve al cerrar.
  useEffect(() => {
    const antes = document.activeElement
    panel.current?.focus()
    return () => {
      // El boton de evaluar se deshabilita y suelta el foco: se vuelve a la respuesta.
      const destino =
        antes instanceof HTMLElement && antes !== document.body
          ? antes
          : document.querySelector<HTMLElement>('main textarea')
      destino?.focus()
    }
  }, [])

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
      if (event.key !== 'Tab' || !panel.current) return
      const controles = Array.from(
        panel.current.querySelectorAll<HTMLElement>('a[href], button:not(:disabled)')
      )
      const i = controles.indexOf(document.activeElement as HTMLElement)
      const siguiente = event.shiftKey
        ? i <= 0
          ? controles.length - 1
          : i - 1
        : (i + 1) % controles.length
      event.preventDefault()
      controles[siguiente]?.focus()
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])

  const isPositive = result.elo_delta_user > 0
  const rankColor = result.rank_color || (result.correct ? 'var(--exito)' : 'var(--borde-control)')

  return (
    <div
      className="fixed inset-0 z-50 !mt-0 flex items-center justify-center bg-slate-950/60 px-4 py-8"
      role="dialog"
      aria-modal="true"
      aria-labelledby="elo-result-title"
      onClick={onClose}
    >
      <div
        ref={panel}
        tabIndex={-1}
        className="w-full max-w-md max-h-full overflow-y-auto rounded-2xl bg-superficie shadow-xl border border-linea"
        onClick={(event) => event.stopPropagation()}
      >
        <div
          className={`px-6 py-5 text-center ${
            result.correct ? 'bg-exito-fondo' : 'bg-error-fondo'
          }`}
        >
          <div className="flex justify-center mb-2">
            {result.correct ? (
              <CheckCircle2 className="h-12 w-12 text-exito" />
            ) : (
              <XCircle className="h-12 w-12 text-error" />
            )}
          </div>
          <h2
            id="elo-result-title"
            className={`text-xl font-bold ${
              result.correct ? 'text-exito' : 'text-error'
            }`}
          >
            {result.correct ? '¡Correcto!' : 'Aún se puede mejorar'}
          </h2>
        </div>

        <div className="p-6 space-y-5">
          <div className="rounded-xl border border-linea bg-fondo p-4 flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-wide text-texto-suave mb-1">Tu ELO</p>
              <p className="text-3xl font-bold font-mono text-texto">
                {displayElo.toLocaleString()}
              </p>
              <p
                className={`text-sm font-semibold mt-1 ${
                  isPositive
                    ? 'text-exito'
                    : result.elo_delta_user < 0
                    ? 'text-error'
                    : 'text-texto-suave'
                }`}
              >
                {isPositive ? '+' : ''}
                {result.elo_delta_user} pts
              </p>
            </div>
            <div className="text-right">
              <p className="text-xs uppercase tracking-wide text-texto-suave mb-1">Rango</p>
              <span
                className="inline-block rounded-md px-2.5 py-1 text-xs font-semibold border"
                style={{
                  color: colorRango(rankColor),
                  borderColor: `color-mix(in srgb, ${rankColor} 33%, transparent)`,
                  backgroundColor: `color-mix(in srgb, ${rankColor} 8%, transparent)`,
                }}
              >
                {result.rank_after}
              </span>
              {result.rank_changed &&
                (isPositive ? (
                  <p className="mt-2 inline-flex items-center gap-1 text-xs font-semibold text-exito">
                    <Sparkles className="h-3.5 w-3.5" />
                    ¡Nuevo rango!
                  </p>
                ) : (
                  <p className="mt-2 text-xs text-texto-suave">Bajaste de rango</p>
                ))}
            </div>
          </div>

          <div className="flex justify-between text-xs text-texto-suave">
            <span>
              Dificultad para ti:{' '}
              <strong className="text-texto">{result.win_probability_label}</strong>
            </span>
            <span>{Math.round(result.expected_probability * 100)}% prob. esperada</span>
          </div>

          {!result.correct && result.correct_output && (
            <div className="rounded-lg border border-error bg-error-fondo p-3">
              <p className="text-[11px] font-semibold uppercase tracking-wide text-error mb-1">
                Solución correcta
              </p>
              <code className="text-sm font-mono text-error whitespace-pre-wrap break-words">
                {result.correct_output}
              </code>
            </div>
          )}

          {!result.counted && (
            <p className="text-xs text-texto-suave text-center">
              El ELO solo cuenta en tu primer intento.
            </p>
          )}

          {!result.correct && result.mismatch && (
            <p className="text-sm font-medium text-texto">{result.mismatch}</p>
          )}

          {abierto && (
            <div className="space-y-2">
              <p className="text-sm text-texto-suave">
                {result.attempts_left === 1
                  ? 'Te queda 1 intento antes de ver la solución.'
                  : `Te quedan ${result.attempts_left} intentos antes de ver la solución.`}
              </p>
              <ListaPistas pistas={result.hints.slice(0, pistas)} />
              <div className="flex flex-wrap gap-4 text-sm">
                {pistas < result.hints.length && (
                  <button
                    type="button"
                    onClick={onPista}
                    className="underline text-texto"
                  >
                    {pistas === 0 ? 'Ver una pista' : 'Ver otra pista'}
                  </button>
                )}
                {onReveal && (
                  <button type="button" onClick={onReveal} className="underline text-texto-suave">
                    Ver solución (no quedará como «Hecho»)
                  </button>
                )}
              </div>
            </div>
          )}

          {result.explanation && (
            <p className="text-sm text-texto-suave leading-relaxed">
              <TextoConCodigo>{result.explanation}</TextoConCodigo>
            </p>
          )}

          <div className="text-center text-[11px] text-texto-suave">
            ELO del puzzle: {result.puzzle_elo_before} → {result.puzzle_elo_after}
          </div>

          <div className="flex gap-3 pt-1">
            <button
              onClick={onClose}
              className={abierto ? 'btn-primary flex-1' : 'btn-secondary flex-1'}
            >
              {abierto ? 'Intentar de nuevo' : 'Ver editor'}
            </button>
            {onNext && (
              <button
                onClick={onNext}
                className={`${abierto ? 'btn-secondary' : 'btn-primary'} flex-[1.4] inline-flex items-center justify-center gap-2`}
              >
                {nextLabel}
                <ArrowRight className="h-4 w-4" />
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default EloResultModal
