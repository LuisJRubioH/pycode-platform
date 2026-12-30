import { useEffect } from 'react'
import { useLocation } from 'react-router-dom'

/**
 * Lleva al `#ancla` de la URL cuando el contenido ya esta pintado. El
 * navegador no puede hacerlo solo: al cargar la pagina el elemento no existe.
 */
export function useIrAlAncla(listo: unknown): void {
  const { hash } = useLocation()
  useEffect(() => {
    if (!listo || !hash) return
    document.getElementById(hash.slice(1))?.scrollIntoView?.({ block: 'start' })
  }, [listo, hash])
}
