import { api } from './api'

/**
 * GET tolerante al "cold start" del backend (Render free se duerme tras
 * ~15 min sin trafico y el primer request puede tardar casi un minuto o
 * devolver 502/503/504 mientras arranca).
 *
 * - Si la respuesta tarda mas de `slowAfterMs`, llama a `onWaking()` para que
 *   la pagina avise al usuario en lugar de quedarse en "Cargando...".
 * - Reintenta ante errores de red o 502/503/504, hasta `retries` veces,
 *   esperando `retryDelayMs` entre intentos.
 */
export async function getWithWake(
  endpoint: string,
  {
    onWaking,
    slowAfterMs = 5000,
    retries = 6,
    retryDelayMs = 10000,
    ...options
  }: RequestInit & {
    onWaking?: () => void
    slowAfterMs?: number
    retries?: number
    retryDelayMs?: number
  } = {}
): Promise<Response> {
  let warned = false
  const warn = () => {
    if (!warned) {
      warned = true
      onWaking?.()
    }
  }
  const timer = setTimeout(warn, slowAfterMs)
  try {
    for (let attempt = 0; ; attempt++) {
      try {
        const res = await api.get(endpoint, options)
        if (![502, 503, 504].includes(res.status) || attempt >= retries) return res
      } catch (err) {
        if (attempt >= retries) throw err
      }
      warn()
      await new Promise((resolve) => setTimeout(resolve, retryDelayMs))
    }
  } finally {
    clearTimeout(timer)
  }
}

export const WAKING_MESSAGE =
  'Despertando el servidor... la primera carga puede tardar hasta un minuto.'

