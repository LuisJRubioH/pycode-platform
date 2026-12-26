/**
 * Rutas de estudio: tipos, llamadas a la API y contexto de la ruta activa.
 */

import { createContext, useContext } from 'react'
import { api } from './api'

export interface RutaTrack {
  track: string
  titulo: string
  opcional: boolean
}

export interface Ruta {
  slug: string
  titulo: string
  descripcion: string
  requiere: string | null
  tracks: RutaTrack[]
  lecciones_total: number
  lecciones_completadas: number
}

export interface RutasRespuesta {
  rutas: Ruta[]
  sugerida: string | null
}

/**
 * Ruta activa del usuario: el slug, `null` si no ha elegido, o `undefined`
 * si no se pudo saber (error o respuesta inesperada).
 */
export async function getRutaActiva(): Promise<string | null | undefined> {
  try {
    const res = await api.get('/users/me/route')
    if (!res.ok) return undefined
    const data = await res.json()
    const route = data?.route
    return route === null || typeof route === 'string' ? route : undefined
  } catch {
    return undefined
  }
}

export async function setRutaActiva(route: string): Promise<boolean> {
  try {
    const res = await api.put('/users/me/route', { route })
    return res.ok
  } catch {
    return false
  }
}

export async function getRutas(): Promise<RutasRespuesta | null> {
  try {
    const res = await api.get('/routes')
    if (!res.ok) return null
    const data = await res.json()
    return Array.isArray(data?.rutas) ? (data as RutasRespuesta) : null
  } catch {
    return null
  }
}

/** La llena `RequiereRuta`; `null` = sin ruta conocida (se muestra todo). */
export const RutaContext = createContext<string | null>(null)

export const useRutaActiva = () => useContext(RutaContext)
