import React from 'react'
import { useTemaStore } from '../stores/temaStore'

/**
 * Logo de la marca segun el modo. Los SVG estan en public/brand/ y traen margen
 * arriba y abajo: la caja 3:1 con object-cover lo recorta sin tocar los archivos.
 */
const Logo: React.FC<{ className?: string }> = ({ className = 'h-14' }) => {
  const modo = useTemaStore((s) => s.modo)
  return (
    <img
      src={`/brand/pycode_logo_${modo}.svg`}
      alt="PyCode"
      width={168}
      height={56}
      className={`aspect-[3/1] object-cover ${className}`}
    />
  )
}

export default Logo
