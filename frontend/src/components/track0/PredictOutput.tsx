import React from 'react'
import DatosIniciales from './DatosIniciales'
import DiagramaFlujo from './DiagramaFlujo'
import { esDiagrama } from './diagrama'
import type { PropsTipo, SpecPredictOutput } from './tipos'
import TextoConCodigo from '../TextoConCodigo'

/**
 * Qué escribe el algoritmo: el alumno anota la salida, una línea por Escribir.
 *
 * La comparación del backend normaliza espacios y líneas vacías del final, así
 * que aquí no hace falta pelearse con el formato.
 */
const PredictOutput: React.FC<PropsTipo<SpecPredictOutput>> = ({
  spec,
  valor,
  onChange,
  detalle,
  deshabilitado,
}) => {
  const salida = (valor.salida as string) ?? ''

  return (
    <div className="mt-3">
      {spec.pseudocodigo && (
        <pre className="text-xs bg-tablero text-texto-tablero rounded-lg p-3 overflow-x-auto">
          <code>{spec.pseudocodigo}</code>
        </pre>
      )}
      {esDiagrama(spec.diagrama) && <DiagramaFlujo diagrama={spec.diagrama} />}
      <DatosIniciales spec={spec} />
      {spec.ayuda && <p className="text-xs text-texto-suave mt-2"><TextoConCodigo>{spec.ayuda}</TextoConCodigo></p>}

      <label className="block mt-3">
        <span className="text-xs font-semibold text-texto-suave">
          Lo que aparece en pantalla (una línea por cada Escribir)
        </span>
        <textarea
          aria-label="Salida del algoritmo"
          value={salida}
          onChange={(e) => onChange({ salida: e.target.value })}
          disabled={deshabilitado}
          rows={5}
          className={`mt-1 w-full rounded-lg border bg-superficie px-3 py-2 font-mono text-sm ${
            detalle?.linea != null ? 'border-error bg-error-fondo' : 'border-borde-control'
          } disabled:bg-superficie-2`}
        />
      </label>
      {detalle?.linea != null && (
        <p className="text-xs text-error">
          Revisa la línea {detalle.linea + 1} de tu respuesta.
        </p>
      )}
    </div>
  )
}

export default PredictOutput
