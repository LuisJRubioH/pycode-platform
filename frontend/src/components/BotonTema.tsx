import React from 'react'
import { Moon, Sun } from 'lucide-react'
import { useTemaStore } from '../stores/temaStore'

const BotonTema: React.FC = () => {
  const { modo, alternar } = useTemaStore()
  const etiqueta = modo === 'oscuro' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'
  const Icono = modo === 'oscuro' ? Sun : Moon

  return (
    <button
      type="button"
      onClick={alternar}
      aria-label={etiqueta}
      title={etiqueta}
      className="inline-flex h-11 w-11 shrink-0 items-center justify-center rounded-md border border-borde-control text-texto hover:bg-superficie-2"
    >
      <Icono className="h-5 w-5" aria-hidden="true" />
    </button>
  )
}

export default BotonTema
