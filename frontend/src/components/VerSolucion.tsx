import React, { useEffect, useState } from 'react'
import { pedirSolucion, type Solucion } from '../services/solucion'
import TextoConCodigo from './TextoConCodigo'

interface Props {
  puzzleId: number
  /** Ya lo intentó al menos una vez: pedirla no vuelve a bajar ELO. */
  intentado: boolean
  /** Resuelto o solución ya vista: se muestra sin avisar. */
  cerrado: boolean
  onRevealed: () => void
}

const VerSolucion: React.FC<Props> = ({ puzzleId, intentado, cerrado, onRevealed }) => {
  const [confirmando, setConfirmando] = useState(false)
  const [solucion, setSolucion] = useState<Solucion | null>(null)
  const [fallo, setFallo] = useState(false)

  useEffect(() => {
    setConfirmando(false)
    setSolucion(null)
    setFallo(false)
  }, [puzzleId])

  const mostrar = async () => {
    setConfirmando(false)
    const datos = await pedirSolucion(puzzleId)
    setFallo(!datos)
    if (!datos) return
    setSolucion(datos)
    onRevealed()
  }

  if (solucion) {
    return (
      <div className="rounded-lg border border-linea bg-superficie-2 p-3 space-y-2">
        <p className="text-sm font-semibold text-texto">Solución</p>
        <code className="block text-sm font-mono text-texto whitespace-pre-wrap break-words">
          {solucion.correct_output}
        </code>
        <p className="text-sm text-texto-suave">
          <TextoConCodigo>{solucion.explanation}</TextoConCodigo>
        </p>
        {solucion.elo_delta_user !== 0 && (
          <p className="text-xs text-error">{solucion.elo_delta_user} pts de ELO</p>
        )}
      </div>
    )
  }

  return (
    <div className="space-y-2">
      {confirmando ? (
        <div className="flex flex-wrap items-center gap-2 text-sm text-texto">
          <span>
            {intentado
              ? 'El puzzle ya no quedará como «Hecho».'
              : 'Cuenta como fallo y baja tu ELO.'}
          </span>
          <button type="button" onClick={mostrar} className="btn-secondary">
            Sí, mostrar
          </button>
          <button
            type="button"
            onClick={() => setConfirmando(false)}
            className="underline text-texto-suave"
          >
            Cancelar
          </button>
        </div>
      ) : (
        <button
          type="button"
          onClick={() => (cerrado ? mostrar() : setConfirmando(true))}
          className="text-sm underline text-texto-suave hover:text-texto"
        >
          Ver solución
        </button>
      )}
      {fallo && (
        <p role="alert" className="text-sm text-error">
          No pudimos cargar la solución. Vuelve a intentarlo.
        </p>
      )}
    </div>
  )
}

export default VerSolucion
