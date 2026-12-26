import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'

import { api } from './api'
import { useAuthStore } from '../stores/authStore'
import { jwt } from '../test/jwt'

const A1 = jwt(1, 'a1')
const A2 = jwt(1, 'a2')
const B1 = jwt(2, 'b1')

const fetchMock = vi.fn()
const reload = vi.fn()
const res = (status: number, body: unknown = {}) => ({
  ok: status < 300,
  status,
  json: async () => body,
})
const pareja = (access: string, refresh: string) =>
  res(200, { access_token: access, refresh_token: refresh })

interface Peticion {
  url: string
  auth?: string
  refresh?: string
}
const peticiones = (): Peticion[] =>
  fetchMock.mock.calls.map(([url, init]) => ({
    url: (url as string).replace('/api/v1', ''),
    auth: (init?.headers as Record<string, string>)?.Authorization?.slice(7),
    refresh: init?.body ? JSON.parse(init.body as string).refresh_token : undefined,
  }))
const a = (url: string) => peticiones().filter((p) => p.url === url)

/** Respuesta que el test suelta cuando quiere. */
function diferida() {
  let soltar!: (valor: unknown) => void
  const promesa = new Promise((resolve) => (soltar = resolve))
  return { promesa, soltar }
}

type Manejador = (p: { auth?: string; refresh?: string }) => unknown
function servidor(rutas: Record<string, Manejador>) {
  fetchMock.mockImplementation(async (url: string, init?: RequestInit) => {
    const corta = url.replace('/api/v1', '')
    if (corta === '/auth/logout') return res(204)
    const manejador = rutas[corta]
    if (!manejador) throw new Error(`peticion inesperada: ${url}`)
    return manejador({
      auth: (init?.headers as Record<string, string>)?.Authorization?.slice(7),
      refresh: init?.body ? JSON.parse(init.body as string).refresh_token : undefined,
    })
  })
}

const store = () => useAuthStore.getState()
const guardado = () => [
  localStorage.getItem('pycode_access_token'),
  localStorage.getItem('pycode_refresh_token'),
]
const enMemoria = () => [store().accessToken, store().refreshToken]
/** Lo que hace otra pestana: escribe en el almacenamiento y este store no se entera. */
function otraPestana(access: string | null, refresh: string | null) {
  if (!access || !refresh) return localStorage.clear()
  localStorage.setItem('pycode_access_token', access)
  localStorage.setItem('pycode_refresh_token', refresh)
}
const usuario = (username: string) => ({
  id: 1,
  username,
  email: '',
  is_active: true,
  created_at: '',
  last_login: null,
})

describe('Carreras de sesion', () => {
  const original = window.location

  beforeEach(() => {
    fetchMock.mockReset()
    reload.mockReset()
    vi.stubGlobal('fetch', fetchMock)
    Object.defineProperty(window, 'location', {
      configurable: true,
      value: { href: '/x', reload },
    })
    useAuthStore.setState({ accountSwitched: false, lostAccess: null })
    store().clearTokens()
    useAuthStore.setState({ lostAccess: null })
    store().setTokens(A1, 'r1')
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    Object.defineProperty(window, 'location', { configurable: true, value: original })
  })

  /** Pide /dato como A y deja el refresco en el aire. */
  async function conRefrescoEnVuelo() {
    const refresco = diferida()
    servidor({
      '/dato': ({ auth }) => (auth === A1 ? res(401) : res(200)),
      '/auth/refresh': () => refresco.promesa,
    })
    const peticion = api.get('/dato')
    await vi.waitFor(() => expect(a('/auth/refresh')).toHaveLength(1))
    return { peticion, refresco }
  }

  it.each([
    ['200', () => pareja(A2, 'r2')],
    ['401', () => res(401)],
  ])('login de otra cuenta durante un refresco que acaba en %s', async (_c, respuesta) => {
    const { peticion, refresco } = await conRefrescoEnVuelo()
    store().setTokens(B1, 'rb')
    refresco.soltar(respuesta())

    expect((await peticion).status).toBe(401)
    expect(enMemoria()).toEqual([B1, 'rb'])
    expect(guardado()).toEqual([B1, 'rb'])
    expect(window.location.href).toBe('/x')
    expect(a('/dato')).toHaveLength(1)
  })

  it('el refresco de una cuenta no se comparte con la siguiente', async () => {
    const primero = diferida()
    servidor({
      '/dato': ({ auth }) => (auth === A2 ? res(200) : res(401)),
      '/auth/refresh': ({ refresh }) =>
        refresh === 'r1' ? primero.promesa : pareja(jwt(2, 'b2'), 'rb2'),
    })
    const deA = api.get('/dato')
    await vi.waitFor(() => expect(a('/auth/refresh')).toHaveLength(1))
    store().setTokens(B1, 'rb')
    const deB = api.get('/dato')
    await vi.waitFor(() => expect(a('/auth/refresh')).toHaveLength(2))
    primero.soltar(pareja(A2, 'r2'))
    await Promise.all([deA, deB])

    expect(a('/auth/refresh').map((p) => p.refresh)).toEqual(['r1', 'rb'])
    expect(a('/dato').map((p) => p.auth)).not.toContain(A2)
    expect(enMemoria()).toEqual([jwt(2, 'b2'), 'rb2'])
  })

  it('logout durante el refresco: no resucita la sesion y revoca el token nuevo', async () => {
    const { peticion, refresco } = await conRefrescoEnVuelo()
    const salida = store().logout()
    refresco.soltar(pareja(A2, 'r2'))
    await salida

    expect((await peticion).status).toBe(401)
    expect(enMemoria()).toEqual([null, null])
    expect(guardado()).toEqual([null, null])
    expect(window.location.href).toBe('/x')
    expect(a('/dato')).toHaveLength(1)
    await vi.waitFor(() =>
      expect(a('/auth/logout').map((p) => p.refresh).sort()).toEqual(['r1', 'r2'])
    )
  })

  it('un 401 que llega despues de entrar con otra cuenta no se reintenta', async () => {
    const dato = diferida()
    servidor({ '/dato': () => dato.promesa })
    const peticion = api.get('/dato')
    store().setTokens(B1, 'rb')
    dato.soltar(res(401))

    expect((await peticion).status).toBe(401)
    expect(a('/dato')).toHaveLength(1)
    expect(a('/auth/refresh')).toHaveLength(0)
    expect(enMemoria()).toEqual([B1, 'rb'])
  })

  it.each([
    ['403', () => res(403)],
    ['200', () => res(200, usuario('ada'))],
  ])('un %s tardio de /auth/me de otra cuenta no toca la actual', async (_c, respuesta) => {
    const me = diferida()
    servidor({ '/auth/me': () => me.promesa })
    const comprobacion = store().checkAuth()
    store().setTokens(B1, 'rb')
    me.soltar(respuesta())
    await comprobacion

    expect(enMemoria()).toEqual([B1, 'rb'])
    expect(store().user).toBeNull()
  })

  it('otra pestana ya roto los tokens: los adopta sin gastar otro refresco', async () => {
    otraPestana(A2, 'r2')
    servidor({ '/dato': ({ auth }) => (auth === A2 ? res(200) : res(401)) })

    expect((await api.get('/dato')).status).toBe(200)
    expect(a('/auth/refresh')).toHaveLength(0)
    expect(enMemoria()).toEqual([A2, 'r2'])
    expect(guardado()).toEqual([A2, 'r2'])
  })

  it('refresco rechazado porque otra pestana roto a la vez: adopta y reintenta', async () => {
    const { peticion, refresco } = await conRefrescoEnVuelo()
    otraPestana(A2, 'r2')
    refresco.soltar(res(401))

    expect((await peticion).status).toBe(200)
    expect(guardado()).toEqual([A2, 'r2'])
    expect(enMemoria()).toEqual([A2, 'r2'])
    expect(window.location.href).toBe('/x')
  })

  it('otra pestana entro con otra cuenta: no reintenta ni borra sus tokens', async () => {
    otraPestana(B1, 'rb')
    servidor({ '/dato': () => res(401), '/auth/refresh': () => res(401) })

    expect((await api.get('/dato')).status).toBe(401)
    expect(a('/dato')).toHaveLength(1)
    expect(guardado()).toEqual([B1, 'rb'])
    expect(reload).toHaveBeenCalledTimes(1)
  })

  describe('otra cuenta en el almacenamiento', () => {
    /** Ningun envio con el token de B ha salido de esta pagina. */
    const sinEnviosComoB = () => {
      expect(peticiones().filter((p) => p.auth === B1 || p.refresh === 'rb')).toEqual([])
      expect(guardado()).toEqual([B1, 'rb'])
      expect(reload).toHaveBeenCalledTimes(1)
    }
    const rechazaA = () =>
      servidor({
        '/dato': ({ auth }) => (auth === B1 ? res(200) : res(401)),
        '/auth/refresh': () => res(401),
      })

    it.each([
      ['otra cuenta', B1],
      ['un token ilegible', 'ilegible'],
    ])('dos api.post seguidos con %s: el segundo no llega al servidor', async (_c, token) => {
      otraPestana(token, 'rb')
      rechazaA()
      expect((await api.post('/dato', { n: 1 })).status).toBe(401)
      expect((await api.post('/dato', { n: 2 })).status).toBe(401)
      await store().checkAuth()

      expect(peticiones().map((p) => [p.url, p.auth])).toEqual([['/dato', A1]])
      expect(guardado()).toEqual([token, 'rb'])
      expect(reload).toHaveBeenCalledTimes(1)
    })

    it.each([
      ['200', () => pareja(A2, 'r2')],
      ['401', () => res(401)],
    ])('cambia durante el refresco (%s): recarga y no vuelve a enviar', async (_c, respuesta) => {
      const { peticion, refresco } = await conRefrescoEnVuelo()
      otraPestana(B1, 'rb')
      refresco.soltar(respuesta())
      await peticion
      await api.post('/dato')

      expect(a('/dato')).toHaveLength(1)
      sinEnviosComoB()
    })

    it('cambia mientras se espera el candado: ni refresco ni reenvio', async () => {
      const request = async (_nombre: string, tarea: () => unknown) => {
        otraPestana(B1, 'rb')
        return tarea()
      }
      vi.stubGlobal('navigator', { locks: { request } })
      rechazaA()
      await api.post('/dato')
      await api.post('/dato')

      expect(a('/auth/refresh')).toHaveLength(0)
      expect(a('/dato')).toHaveLength(1)
      sinEnviosComoB()
    })

    it.each([
      ['200', () => res(200, usuario('ada'))],
      ['403', () => res(403)],
    ])('lo detecta checkAuth (%s): recarga sin tocar la sesion de B', async (_c, respuesta) => {
      otraPestana(B1, 'rb')
      servidor({ '/auth/me': respuesta, '/dato': () => res(200) })
      await store().checkAuth()
      await api.post('/dato')

      expect(store().user).toBeNull()
      expect(a('/dato')).toHaveLength(0)
      sinEnviosComoB()
    })

    it('tras cerrar A desde fuera, entrar B tambien recarga', async () => {
      otraPestana(null, null)
      servidor({ '/auth/me': () => res(403), '/dato': () => res(401) })
      await store().checkAuth()
      expect(enMemoria()).toEqual([null, null])
      otraPestana(B1, 'rb')
      await api.post('/dato')
      await api.post('/dato')

      sinEnviosComoB()
    })
  })

  describe('no recarga', () => {
    it('con login y logout en esta pestana', async () => {
      servidor({ '/dato': () => res(200), '/auth/me': () => res(200, usuario('bea')) })
      store().setTokens(B1, 'rb')
      await store().checkAuth()
      await api.post('/dato')
      await store().logout()
      store().setTokens(A1, 'r1')
      await api.post('/dato')

      expect(reload).not.toHaveBeenCalled()
      expect(a('/dato').map((p) => p.auth)).toEqual([B1, A1])
    })

    it('cuando los tokens de la misma cuenta se rotan', async () => {
      otraPestana(A2, 'r2')
      servidor({ '/dato': ({ auth }) => (auth === A2 ? res(200) : res(401)) })
      expect((await api.post('/dato')).status).toBe(200)
      expect(reload).not.toHaveBeenCalled()
    })

    it.each([
      ['nunca tuvo sesion', async () => useAuthStore.setState({ lostAccess: null })],
      ['cerro la suya a mano', () => store().logout()],
    ])('en una pestana que %s', async (_c, preparar) => {
      if (_c === 'nunca tuvo sesion') store().clearTokens()
      await preparar()
      otraPestana(B1, 'rb')
      servidor({ '/dato': () => res(401), '/auth/refresh': () => res(401) })
      await api.get('/dato')
      expect(reload).not.toHaveBeenCalled()
    })
  })

  it('logout en otra pestana: no pide refresco ni resucita la sesion', async () => {
    otraPestana(null, null)
    servidor({
      '/dato': () => res(401),
      '/auth/refresh': () => pareja(A2, 'r2'),
    })

    await api.get('/dato')
    expect(a('/auth/refresh')).toHaveLength(0)
    expect(enMemoria()).toEqual([null, null])
    expect(guardado()).toEqual([null, null])
  })

  it.each([
    ['dentro del candado', false],
    ['con el refresco ya enviado', true],
  ])('otra pestana dio la sesion por rechazada (%s): va a /login', async (_c, enviado) => {
    if (enviado) {
      const { peticion, refresco } = await conRefrescoEnVuelo()
      otraPestana(null, null)
      refresco.soltar(res(401))
      await peticion
    } else {
      // La pestana que tenia el candado recibio el 401 y limpio el almacenamiento.
      const request = async (_nombre: string, tarea: () => unknown) => {
        otraPestana(null, null)
        return tarea()
      }
      vi.stubGlobal('navigator', { locks: { request } })
      servidor({ '/dato': () => res(401) })
      await api.get('/dato')
      expect(a('/auth/refresh')).toHaveLength(0)
    }

    expect(window.location.href).toBe('/login')
    expect(enMemoria()).toEqual([null, null])
    expect(guardado()).toEqual([null, null])
  })

  it.each([
    ['dentro del candado', false],
    ['con el refresco ya enviado', true],
  ])('logout en esta pestana (%s): no redirige', async (_c, enviado) => {
    const turno = diferida()
    const refresco = diferida()
    if (!enviado) {
      const request = async (_nombre: string, tarea: () => unknown) => {
        await turno.promesa
        return tarea()
      }
      vi.stubGlobal('navigator', { locks: { request } })
    }
    servidor({ '/dato': () => res(401), '/auth/refresh': () => refresco.promesa })
    const peticion = api.get('/dato')
    await vi.waitFor(() => expect(a('/dato')).toHaveLength(1))
    await new Promise((r) => setTimeout(r))
    await store().logout()
    turno.soltar(undefined)
    refresco.soltar(res(401))
    await peticion

    expect(window.location.href).toBe('/x')
  })

  describe('plazo del refresco', () => {
    it('un refresco colgado se aborta, conserva la sesion y libera el turno', async () => {
      const plazo = new AbortController()
      const timeout = vi.spyOn(AbortSignal, 'timeout').mockReturnValue(plazo.signal)
      servidor({ '/dato': ({ auth }) => (auth === A2 ? res(200) : res(401)) })
      const base = fetchMock.getMockImplementation()!
      let colgar = true
      fetchMock.mockImplementation((url: string, init?: RequestInit) => {
        if (!url.endsWith('/auth/refresh')) return base(url, init)
        if (!colgar) return Promise.resolve(pareja(A2, 'r2'))
        return new Promise((_resolve, reject) =>
          init?.signal?.addEventListener('abort', () => reject(new Error('aborted')))
        )
      })
      const peticion = api.get('/dato')
      await vi.waitFor(() => expect(a('/auth/refresh')).toHaveLength(1))
      expect(timeout.mock.calls[0][0]).toBeGreaterThanOrEqual(90_000)
      plazo.abort()

      expect((await peticion).status).toBe(401)
      expect(enMemoria()).toEqual([A1, 'r1'])
      expect(window.location.href).toBe('/x')

      colgar = false
      expect((await api.get('/dato')).status).toBe(200)
      timeout.mockRestore()
    })

    it('sin AbortSignal.timeout el refresco sigue funcionando', async () => {
      vi.stubGlobal('AbortSignal', {})
      servidor({
        '/dato': ({ auth }) => (auth === A2 ? res(200) : res(401)),
        '/auth/refresh': () => pareja(A2, 'r2'),
      })
      expect((await api.get('/dato')).status).toBe(200)
    })
  })

  it('logout en otra pestana durante el refresco: no resucita y revoca', async () => {
    const { peticion, refresco } = await conRefrescoEnVuelo()
    otraPestana(null, null)
    refresco.soltar(pareja(A2, 'r2'))

    expect((await peticion).status).toBe(401)
    expect(guardado()).toEqual([null, null])
    expect(enMemoria()).toEqual([null, null])
    await vi.waitFor(() => expect(a('/auth/logout').map((p) => p.refresh)).toEqual(['r2']))
  })

  it('con navigator.locks, lee el almacenamiento al obtener el turno', async () => {
    // La pestana que tenia el candado roto los tokens mientras esta esperaba.
    const request = vi.fn(async (_nombre: string, tarea: () => unknown) => {
      otraPestana(A2, 'r2')
      return tarea()
    })
    vi.stubGlobal('navigator', { locks: { request } })
    servidor({ '/dato': ({ auth }) => (auth === A2 ? res(200) : res(401)) })

    expect((await api.get('/dato')).status).toBe(200)
    expect(request).toHaveBeenCalledWith('pycode-refresh', expect.any(Function))
    expect(a('/auth/refresh')).toHaveLength(0)
  })

  it('varias peticiones a la vez: un solo refresco, y si se rechaza redirige', async () => {
    servidor({ '/dato': () => res(401), '/auth/refresh': () => res(401) })
    await Promise.all([
      api.get('/dato', { redirectOnAuthFailure: false }),
      api.get('/dato'),
    ])

    expect(a('/auth/refresh')).toHaveLength(1)
    expect(window.location.href).toBe('/login')
  })
})
