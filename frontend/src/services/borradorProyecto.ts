/**
 * Borrador de un proyecto, guardado en este navegador. Va separado por cuenta:
 * en un computador compartido nadie abre el codigo de otra persona.
 */
import { accountOf } from './session'

export type Archivos = Record<string, string>

function clave(slug: string): string | null {
  const cuenta = accountOf(localStorage.getItem('pycode_access_token') ?? '')
  return cuenta && `pycode:proyecto:${cuenta}:${slug}`
}

export function leerBorrador(slug: string): Archivos | null {
  try {
    const k = clave(slug)
    const datos: unknown = JSON.parse((k && localStorage.getItem(k)) || 'null')
    if (!datos || typeof datos !== 'object') return null
    const archivos = Object.entries(datos).filter(([, c]) => typeof c === 'string')
    return archivos.length ? (Object.fromEntries(archivos) as Archivos) : null
  } catch {
    return null
  }
}

/** `false` si no se pudo guardar (almacenamiento lleno o bloqueado). */
export function guardarBorrador(slug: string, archivos: Archivos): boolean {
  try {
    const k = clave(slug)
    if (!k) return false
    localStorage.setItem(k, JSON.stringify(archivos))
    return true
  } catch {
    return false
  }
}

export function borrarBorrador(slug: string): void {
  try {
    const k = clave(slug)
    if (k) localStorage.removeItem(k)
  } catch {
    // Sin almacenamiento no hay nada que borrar.
  }
}
