/**
 * Centralized API service.
 * Auto-inyecta el access_token y, ante un 401, intenta una vez refrescar
 * con el refresh_token antes de propagar el error o forzar logout.
 */

import { useAuthStore } from '../stores/authStore'
import { sameAccount } from './session'

const API_BASE = '/api/v1'
const REFRESH_LOCK = 'pycode-refresh'
// Amplio a proposito (arranque en frio del backend): solo evita que un refresco
// colgado retenga el candado para siempre.
const REFRESH_TIMEOUT_MS = 120_000

interface RequestOptions extends RequestInit {
  skipAuth?: boolean
  /** `false`: si la sesion ya no vale se limpia, pero sin saltar a /login. */
  redirectOnAuthFailure?: boolean
}

interface RetryFlags {
  __pycodeRetry?: boolean
  __pycodeAdopted?: boolean
}

// `rejected`: el servidor no acepta el refresh token, la sesion termino.
// `unavailable`: fallo pasajero (red, 5xx, 429); la sesion se conserva.
// `stale`: entretanto hubo login o logout; la peticion falla sin tocar nada.
type RefreshResult = { token: string } | 'rejected' | 'unavailable' | 'stale'

// El refresco en curso solo se comparte entre peticiones del mismo token.
let refreshing: { from: string; result: Promise<RefreshResult> } | null = null

/**
 * El token guardado ya no es `from`. Se sigue solo si es la misma cuenta. Sin
 * sesion y sin logout en esta pestana, otra la dio por terminada: `rejected`.
 */
function sessionChanged(access: string | null, logouts: number): RefreshResult {
  const { accessToken: current, logoutCount } = useAuthStore.getState()
  if (current) return sameAccount(access, current) ? { token: current } : 'stale'
  return logoutCount === logouts ? 'rejected' : 'stale'
}

async function requestRefresh(
  from: string,
  access: string | null,
  logouts: number
): Promise<RefreshResult> {
  const sync = () => useAuthStore.getState().syncTokens()
  // Otra pestana pudo rotar el token mientras se esperaba el turno.
  if (!sync()) return 'stale'
  if (useAuthStore.getState().refreshToken !== from) return sessionChanged(access, logouts)
  try {
    const r = await fetch(`${API_BASE}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: from }),
      // Al abortar cae en el `catch`: `unavailable`.
      signal:
        typeof AbortSignal.timeout === 'function'
          ? AbortSignal.timeout(REFRESH_TIMEOUT_MS)
          : undefined,
    })
    const data = r.ok ? await r.json() : null
    const usable = sync()
    if (!usable || useAuthStore.getState().refreshToken !== from) {
      // El token recien emitido no se va a usar: se revoca.
      if (data) void revokeRefreshToken(data.refresh_token)
      return usable ? sessionChanged(access, logouts) : 'stale'
    }
    if (data) {
      useAuthStore.getState().setTokens(data.access_token, data.refresh_token)
      return { token: data.access_token as string }
    }
    if (r.status !== 401 && r.status !== 403) return 'unavailable'
    useAuthStore.getState().clearTokens()
    return 'rejected'
  } catch {
    return 'unavailable'
  }
}

async function revokeRefreshToken(refresh: string): Promise<void> {
  try {
    await fetch(`${API_BASE}/auth/logout`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refresh }),
    })
  } catch {
    // Sin red: el token caduca solo.
  }
}

function refreshSession(): Promise<RefreshResult> {
  const state = useAuthStore.getState()
  const { refreshToken: from, accessToken: access, logoutCount: logouts, clearTokens } = state
  if (!from) {
    clearTokens()
    return Promise.resolve('rejected')
  }
  if (refreshing?.from !== from) {
    const run = () => requestRefresh(from, access, logouts)
    // El candado evita que dos pestanas gasten el mismo refresh token a la vez.
    const locks = typeof navigator !== 'undefined' ? navigator.locks : undefined
    const turn = async (): Promise<RefreshResult> =>
      locks ? await locks.request(REFRESH_LOCK, run) : run()
    const result: Promise<RefreshResult> = turn().finally(() => {
      if (refreshing?.result === result) refreshing = null
    })
    refreshing = { from, result }
  }
  return refreshing.result
}

export async function apiRequest(
  endpoint: string,
  options: RequestOptions & RetryFlags = {}
): Promise<Response> {
  const {
    skipAuth = false,
    redirectOnAuthFailure = true,
    headers: customHeaders,
    __pycodeRetry,
    __pycodeAdopted,
    ...rest
  } = options

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(customHeaders as Record<string, string>),
  }

  // La pagina muestra datos de otra cuenta y se esta recargando: nada sale.
  if (!skipAuth && useAuthStore.getState().accountSwitched) {
    return new Response(null, { status: 401 })
  }

  const sent = skipAuth ? null : useAuthStore.getState().accessToken
  const logouts = useAuthStore.getState().logoutCount
  if (sent) {
    headers['Authorization'] = `Bearer ${sent}`
  }

  const response = await fetch(`${API_BASE}${endpoint}`, { headers, ...rest })

  if (response.status !== 401 || skipAuth || __pycodeRetry) return response

  const toLogin = () => {
    if (redirectOnAuthFailure && typeof window !== 'undefined') {
      window.location.href = '/login'
    }
    return response
  }

  // Logout en esta pestana mientras la peticion estaba en vuelo: sin redirigir.
  // Si la sesion termino por otra via, si. Con login de otra cuenta, nada.
  const { accessToken: before, logoutCount } = useAuthStore.getState()
  if (sent && !before) return logoutCount === logouts ? toLogin() : response
  if (before && !sameAccount(sent, before)) return response

  // Otra pestana pudo cambiar la sesion guardada.
  if (!useAuthStore.getState().syncTokens()) return response
  const current = useAuthStore.getState().accessToken
  if (before && !current) return toLogin()
  if (current && !sameAccount(sent, current)) return response
  if (current && current !== sent && !__pycodeAdopted) {
    // Los tokens ya se rotaron: se reintenta con los vigentes.
    return apiRequest(endpoint, { ...options, __pycodeAdopted: true })
  }

  const result = await refreshSession()
  if (typeof result === 'object') {
    return apiRequest(endpoint, { ...options, __pycodeRetry: true })
  }
  return result === 'rejected' ? toLogin() : response
}

export const api = {
  get: (endpoint: string, options?: RequestOptions) =>
    apiRequest(endpoint, { method: 'GET', ...options }),

  post: (endpoint: string, body?: unknown, options?: RequestOptions) =>
    apiRequest(endpoint, {
      method: 'POST',
      body: body ? JSON.stringify(body) : undefined,
      ...options,
    }),

  put: (endpoint: string, body?: unknown, options?: RequestOptions) =>
    apiRequest(endpoint, {
      method: 'PUT',
      body: body ? JSON.stringify(body) : undefined,
      ...options,
    }),

  delete: (endpoint: string, options?: RequestOptions) =>
    apiRequest(endpoint, { method: 'DELETE', ...options }),
}
