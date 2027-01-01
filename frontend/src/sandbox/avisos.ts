import { useSyncExternalStore } from 'react'

/**
 * Lo que hace el sandbox ANTES de correr el codigo del alumno (descargar Python
 * o librerias). Es comun a todas las paginas que ejecutan codigo: sin esto, una
 * descarga lenta se ve igual que un editor colgado.
 */
export interface AvisoSandbox {
  texto: string
  /** `Date.now()` de cuando empezo. */
  desde: number
}

let actual: AvisoSandbox | null = null
const oyentes = new Set<() => void>()

/** Cadena vacia = ya no se esta preparando nada. */
export function avisar(texto: string): void {
  if (texto === (actual?.texto ?? '')) return
  actual = texto ? { texto, desde: Date.now() } : null
  oyentes.forEach((f) => f())
}

export function useAvisoSandbox(): AvisoSandbox | null {
  return useSyncExternalStore(
    (f) => {
      oyentes.add(f)
      return () => oyentes.delete(f)
    },
    () => actual,
  )
}
