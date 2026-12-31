import React from 'react'
import { enPseudocodigo } from './diagrama'
import type { SpecConDatos } from './tipos'

/** Con que datos se sigue el algoritmo: los que ya estan y los que se leen. */
const DatosIniciales: React.FC<{ spec: SpecConDatos }> = ({ spec }) => {
  const valores = Object.entries(spec.valores ?? {})
  const entradas = spec.entradas ?? []
  if (!valores.length && !entradas.length) return null

  return (
    <dl className="mt-3 space-y-2 text-xs text-texto-suave">
      {valores.length > 0 && (
        <div>
          <dt className="font-semibold">Datos iniciales</dt>
          {valores.map(([nombre, v]) => (
            <dd key={nombre} className="break-words font-mono text-texto">
              {nombre} = {enPseudocodigo(v)}
            </dd>
          ))}
        </div>
      )}
      {entradas.length > 0 && (
        <div>
          <dt className="font-semibold">Datos que se leen, en orden</dt>
          <dd className="break-words font-mono text-texto">
            {entradas.map(enPseudocodigo).join(', ')}
          </dd>
        </div>
      )}
    </dl>
  )
}

export default DatosIniciales
