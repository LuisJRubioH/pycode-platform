/**
 * Authentication store using Zustand.
 * Manages user state, JWT token persistence, and auth actions.
 */

import { create } from 'zustand'

import { api } from '../services/api'
import { errorDesdeRespuesta } from '../services/erroresApi'
import { sameAccount } from '../services/session'

interface User {
  id: number
  username: string
  email: string
  is_active: boolean
  created_at: string
  last_login: string | null
}

interface AuthState {
  user: User | null
  accessToken: string | null
  refreshToken: string | null
  isAuthenticated: boolean
  isLoading: boolean
  /** Cierres de sesion pedidos en ESTA pestana. */
  logoutCount: number
  /** Token que se tenia al perder la sesion sin haber pedido el logout. */
  lostAccess: string | null
  /** Otra pestana entro con otra cuenta: esta pagina se esta recargando. */
  accountSwitched: boolean

  setTokens: (access: string, refresh: string) => void
  clearTokens: () => void
  /**
   * Adopta los tokens que haya dejado otra pestana. Si son de otra cuenta no
   * los adopta: recarga la pagina y devuelve `false`.
   */
  syncTokens: () => boolean

  login: (email: string, password: string) => Promise<void>
  register: (username: string, email: string, password: string) => Promise<void>
  logout: () => Promise<void>
  checkAuth: () => Promise<void>
}

const API_BASE = '/api/v1'
const ACCESS_KEY = 'pycode_access_token'
const REFRESH_KEY = 'pycode_refresh_token'
const LEGACY_KEY = 'pycode_token'

function bootstrapAccess(): string | null {
  const stored = localStorage.getItem(ACCESS_KEY)
  if (stored) return stored
  const legacy = localStorage.getItem(LEGACY_KEY)
  if (legacy) {
    localStorage.setItem(ACCESS_KEY, legacy)
    localStorage.removeItem(LEGACY_KEY)
    return legacy
  }
  return null
}

const initialAccess = bootstrapAccess()
const initialRefresh = localStorage.getItem(REFRESH_KEY)

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  accessToken: initialAccess,
  refreshToken: initialRefresh,
  isAuthenticated: !!initialAccess,
  isLoading: false,
  logoutCount: 0,
  lostAccess: null,
  accountSwitched: false,

  setTokens: (access, refresh) => {
    localStorage.setItem(ACCESS_KEY, access)
    localStorage.setItem(REFRESH_KEY, refresh)
    set({ accessToken: access, refreshToken: refresh, isAuthenticated: true, lostAccess: null })
  },

  clearTokens: () => {
    localStorage.removeItem(ACCESS_KEY)
    localStorage.removeItem(REFRESH_KEY)
    localStorage.removeItem(LEGACY_KEY)
    set({
      lostAccess: get().accessToken ?? get().lostAccess,
      accessToken: null,
      refreshToken: null,
      user: null,
      isAuthenticated: false,
    })
  },

  syncTokens: () => {
    if (get().accountSwitched) return false
    const access = localStorage.getItem(ACCESS_KEY)
    const refresh = localStorage.getItem(REFRESH_KEY)
    const { accessToken, refreshToken, user, lostAccess } = get()
    if (access === accessToken && refresh === refreshToken) return true
    // Lo que hay en pantalla es de la cuenta que tenia esta pestana.
    const mine = accessToken ?? lostAccess
    if (mine && access && !sameAccount(mine, access)) {
      set({ accountSwitched: true })
      window.location.reload()
      return false
    }
    set({
      accessToken: access,
      refreshToken: refresh,
      isAuthenticated: !!access,
      lostAccess: access ? null : mine,
      user: access ? user : null,
    })
    return true
  },

  login: async (email: string, password: string) => {
    set({ isLoading: true })
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email, password }),
    })
    if (!response.ok) {
      set({ isLoading: false })
      throw await errorDesdeRespuesta(response, 'Error al iniciar sesión')
    }
    const data = await response.json()
    get().setTokens(data.access_token, data.refresh_token)
    set({
      user: {
        id: data.user_id,
        username: data.username,
        email,
        is_active: true,
        created_at: '',
        last_login: null,
      },
      isLoading: false,
    })
  },

  register: async (username: string, email: string, password: string) => {
    set({ isLoading: true })
    const response = await fetch(`${API_BASE}/auth/register`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, email, password }),
    })
    if (!response.ok) {
      set({ isLoading: false })
      throw await errorDesdeRespuesta(response, 'Error al registrar')
    }
    set({ isLoading: false })
  },

  logout: async () => {
    // Se revoca lo guardado: otra pestana pudo rotarlo.
    const refresh = localStorage.getItem(REFRESH_KEY)
    // Primero se limpia: un refresco que termine ahora ya ve la sesion cerrada.
    get().clearTokens()
    set({ logoutCount: get().logoutCount + 1, lostAccess: null })
    if (refresh) {
      try {
        await fetch(`${API_BASE}/auth/logout`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ refresh_token: refresh }),
        })
      } catch {
        // Network error: the tokens are already cleared locally
      }
    }
  },

  // Carga el usuario de la sesion guardada (tras recargar solo quedan los
  // tokens). Solo cierra la sesion si el servidor la rechaza: un fallo de red,
  // un 5xx o un 429 la dejan como estaba. No redirige, para no sacar a nadie
  // de una pagina publica.
  checkAuth: async () => {
    const token = get().accessToken
    if (!token) {
      set({ isAuthenticated: false, user: null })
      return
    }
    // Una respuesta tardia no debe tocar la sesion de otra cuenta.
    const sameSession = () => get().syncTokens() && sameAccount(token, get().accessToken)
    try {
      const response = await api.get('/auth/me', { redirectOnAuthFailure: false })
      if (response.ok) {
        const user = await response.json()
        if (sameSession() && !get().user) set({ user, isAuthenticated: true })
      } else if (response.status === 403 && sameSession()) {
        // Cuenta desactivada. El 401 ya lo resuelve `apiRequest`.
        get().clearTokens()
      }
    } catch {
      // Sin red: se conserva la sesion.
    }
  },
}))
