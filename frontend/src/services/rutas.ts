/**
 * Rutas de estudio: tipos, llamadas a la API y contexto de la ruta activa.
 */

import { createContext, useContext } from 'react'
import { useAuthStore } from '../stores/authStore'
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
 * Varias partes de la pagina piden lo mismo al abrirse: mientras la respuesta
 * esta en camino se comparte. Al llegar se olvida, asi que no guarda datos
 * viejos, y cambiar de sesion no reutiliza la peticion de otra cuenta.
 */
function compartida<T>(pedir: () => Promise<T>) {
  let enCamino: { token: string | null; promesa: Promise<T> } | null = null
  return {
    pedir(): Promise<T> {
      const token = useAuthStore.getState().accessToken
      if (enCamino?.token === token) return enCamino.promesa
      const promesa = pedir().finally(() => {
        if (enCamino?.promesa === promesa) enCamino = null
      })
      enCamino = { token, promesa }
      return promesa
    },
    /** Algo cambio en el servidor: la que esta en camino ya no vale. */
    olvidar() {
      enCamino = null
    },
  }
}

/**
 * Ruta activa del usuario: el slug, `null` si no ha elegido, o `undefined`
 * si no se pudo saber (error o respuesta inesperada).
 */
const rutaActiva = compartida(async (): Promise<string | null | undefined> => {
  try {
    const res = await api.get('/users/me/route')
    if (!res.ok) return undefined
    const data = await res.json()
    const route = data?.route
    return route === null || typeof route === 'string' ? route : undefined
  } catch {
    return undefined
  }
})
export const getRutaActiva = rutaActiva.pedir

export async function setRutaActiva(route: string): Promise<boolean> {
  try {
    const res = await api.put('/users/me/route', { route })
    return res.ok
  } catch {
    return false
  } finally {
    rutaActiva.olvidar()
  }
}

const rutas = compartida(async (): Promise<RutasRespuesta | null> => {
  try {
    const res = await api.get('/routes')
    if (!res.ok) return null
    const data = await res.json()
    return Array.isArray(data?.rutas) ? (data as RutasRespuesta) : null
  } catch {
    return null
  }
})
export const getRutas = rutas.pedir
/** Tras completar algo, para que el avance no salga de una respuesta anterior. */
export const olvidarRutas = rutas.olvidar

/** La llena `RequiereRuta`; `null` = sin ruta conocida (se muestra todo). */
export const RutaContext = createContext<string | null>(null)

export const useRutaActiva = () => useContext(RutaContext)
