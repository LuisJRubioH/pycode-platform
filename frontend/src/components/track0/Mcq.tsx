import React from 'react'
import type { PropsTipo, SpecMcq } from './tipos'
import TextoConCodigo from '../TextoConCodigo'

/**
 * Opción múltiple conceptual. Los distractores son errores reales, así que al
 * fallar el backend devuelve una pista, no la opción correcta.
 */
const Mcq: React.FC<PropsTipo<SpecMcq>> = ({ spec, valor, onChange, deshabilitado }) => {
  const elegida = valor.opcion as number | undefined

  return (
    <div className="mt-3">
      {spec.pseudocodigo && (
        <pre className="text-xs bg-tablero text-texto-tablero rounded-lg p-3 overflow-x-auto">
          <code>{spec.pseudocodigo}</code>
        </pre>
      )}
      {spec.pregunta && <p className="text-sm text-texto mt-2"><TextoConCodigo>{spec.pregunta}</TextoConCodigo></p>}

      <div className="mt-2 space-y-2">
        {(spec.opciones || []).map((opcion, i) => (
          <label
            key={opcion}
            className={`flex items-start gap-2 rounded-lg border px-3 py-2 text-sm cursor-pointer ${
              elegida === i ? 'border-principal bg-superficie-2' : 'border-linea'
            } ${deshabilitado ? 'cursor-default opacity-70' : ''}`}
          >
            <input
              type="radio"
              className="mt-1"
              checked={elegida === i}
              disabled={deshabilitado}
              onChange={() => onChange({ opcion: i })}
            />
            <span className="min-w-0 text-texto">
              <TextoConCodigo>{opcion}</TextoConCodigo>
            </span>
          </label>
        ))}
      </div>
    </div>
  )
}

export default Mcq
