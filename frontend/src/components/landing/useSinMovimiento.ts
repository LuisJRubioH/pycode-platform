import { useEffect, useState } from 'react'

const CONSULTA = '(prefers-reduced-motion: reduce)'

export function useSinMovimiento(): boolean {
  const consulta = () =>
    typeof window.matchMedia === 'function' ? window.matchMedia(CONSULTA) : null
  const [sinMovimiento, setSinMovimiento] = useState(() => consulta()?.matches ?? false)

  useEffect(() => {
    const media = consulta()
    if (!media?.addEventListener) return
    const alCambiar = () => setSinMovimiento(media.matches)
    media.addEventListener('change', alCambiar)
    return () => media.removeEventListener('change', alCambiar)
  }, [])

  return sinMovimiento
}
