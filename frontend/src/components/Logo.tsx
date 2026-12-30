import React from 'react'
import { useTemaStore } from '../stores/temaStore'

/** Logo de la marca segun el modo. Los SVG estan en public/brand/. */
const Logo: React.FC<{ className?: string }> = ({ className = 'h-11' }) => {
  const modo = useTemaStore((s) => s.modo)
  return (
    <img
      src={`/brand/pycode_logo_${modo}.svg`}
      alt="PyCode"
      width={102}
      height={44}
      className={`w-auto ${className}`}
    />
  )
}

export default Logo
