import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'

vi.mock('../components/Layout', async () => {
  const { Outlet } = await import('react-router-dom')
  const { useAuthStore } = await import('../stores/authStore')
  const Cabecera = () => <p>usuario: {useAuthStore((s) => s.user?.username) ?? '-'}</p>
  return {
    default: () => (
      <>
        <Cabecera />
        <Outlet />
      </>
    ),
  }
})
vi.mock('../pages/CertificateVerify', () => ({ default: () => <p>Pagina publica</p> }))

import App from '../App'
import { api } from '../services/api'
import { useAuthStore } from './authStore'

import { jwt } from '../test/jwt'

const VIEJO = jwt(1, 'viejo')
const NUEVO = jwt(1, 'nuevo')

const fetchMock = vi.fn()
const res = (status: number, body: unknown = {}) => ({
  ok: status < 300,
  status,
  json: async () => body,
})
const llamadas = () => fetchMock.mock.calls.map((c) => c[0] as string)

/** `/auth/me` y `/auth/refresh` responden lo que diga cada caso. */
function servidor(me: (token: string) => unknown, refresh?: () => unknown) {
  fetchMock.mockImplementation(async (url: string, init?: RequestInit) => {
    if (url === '/api/v1/auth/me') {
      const cabeceras = init?.headers as Record<string, string>
      return me(cabeceras.Authorization)
    }
    if (url === '/api/v1/auth/refresh' && refresh) return refresh()
    throw new Error(`peticion inesperada: ${url}`)
  })
}

const abrir = () =>
  render(
    <MemoryRouter initialEntries={['/verify/abc']}>
      <App />
    </MemoryRouter>
  )

const sesion = () => {
  const { accessToken, refreshToken, isAuthenticated } = useAuthStore.getState()
  return { accessToken, refreshToken, isAuthenticated }
}
const INTACTA = { accessToken: VIEJO, refreshToken: 'r1', isAuthenticated: true }
const CERRADA = { accessToken: null, refreshToken: null, isAuthenticated: false }

describe('Sesion al arrancar la app', () => {
  const original = window.location

  beforeEach(() => {
    fetchMock.mockReset()
    vi.stubGlobal('fetch', fetchMock)
    Object.defineProperty(window, 'location', {
      configurable: true,
      value: { href: 'http://localhost/verify/abc' },
    })
    useAuthStore.getState().clearTokens()
    useAuthStore.getState().setTokens(VIEJO, 'r1')
  })

  afterEach(() => {
    vi.unstubAllGlobals()
    Object.defineProperty(window, 'location', { configurable: true, value: original })
  })

  it('con token pide el usuario una vez y lo muestra', async () => {
    servidor(() => res(200, { username: 'ada' }))
    abrir()
    expect(await screen.findByText('usuario: ada')).toBeInTheDocument()
    expect(llamadas()).toEqual(['/api/v1/auth/me'])
  })

  it('sin token no pide nada', async () => {
    useAuthStore.getState().clearTokens()
    abrir()
    expect(await screen.findByText('Pagina publica')).toBeInTheDocument()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it.each([
    ['un 500', () => res(500)],
    ['un 503', () => res(503)],
    ['un 429', () => res(429)],
    [
      'un fallo de red',
      () => {
        throw new TypeError('red')
      },
    ],
  ])('%s en /auth/me conserva la sesion sin reintentar', async (_caso, me) => {
    servidor(me)
    await useAuthStore.getState().checkAuth()
    expect(sesion()).toEqual(INTACTA)
    expect(llamadas()).toEqual(['/api/v1/auth/me'])
  })

  it('con el access caducado lo refresca y carga el usuario', async () => {
    servidor(
      (auth) => (auth === `Bearer ${NUEVO}` ? res(200, { username: 'ada' }) : res(401)),
      () => res(200, { access_token: NUEVO, refresh_token: 'r2' })
    )
    await useAuthStore.getState().checkAuth()
    expect(useAuthStore.getState().user?.username).toBe('ada')
    expect(sesion().accessToken).toBe(NUEVO)
  })

  it.each([
    ['un 500', () => res(500)],
    ['un 429', () => res(429)],
    [
      'un fallo de red',
      () => {
        throw new TypeError('red')
      },
    ],
  ])('%s al refrescar no cierra la sesion, ni aqui ni en otras peticiones', async (_c, refresh) => {
    servidor(() => res(401), refresh)
    await useAuthStore.getState().checkAuth()
    expect(sesion()).toEqual(INTACTA)
    expect((await api.get('/auth/me')).status).toBe(401)
    expect(sesion()).toEqual(INTACTA)
    expect(window.location.href).toBe('http://localhost/verify/abc')
  })

  it('sesion rechazada: se limpia sin sacar de la pagina publica', async () => {
    servidor(
      () => res(401),
      () => res(401)
    )
    abrir()
    await waitFor(() => expect(sesion()).toEqual(CERRADA))
    expect(window.location.href).toBe('http://localhost/verify/abc')
    expect(screen.getByText('Pagina publica')).toBeInTheDocument()
  })

  it('en el resto de peticiones una sesion rechazada sigue llevando a /login', async () => {
    servidor(
      () => res(401),
      () => res(401)
    )
    await api.get('/auth/me')
    expect(sesion()).toEqual(CERRADA)
    expect(window.location.href).toBe('/login')
  })

  it('una cuenta desactivada (403) cierra la sesion', async () => {
    servidor(() => res(403))
    await useAuthStore.getState().checkAuth()
    expect(sesion()).toEqual(CERRADA)
  })
})
