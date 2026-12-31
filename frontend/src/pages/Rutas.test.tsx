import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'

const getMock = vi.fn()
const putMock = vi.fn()
vi.mock('../services/api', () => ({
  api: {
    get: (...args: unknown[]) => getMock(...args),
    put: (...args: unknown[]) => putMock(...args),
  },
}))

vi.mock('../components/Layout', async () => {
  const { Outlet } = await import('react-router-dom')
  return { default: () => <Outlet /> }
})
// Las paginas que no deben redirigir solo se comprueban como destino.
vi.mock('./Login', () => ({ default: () => <p>Pagina login</p> }))
vi.mock('./Register', () => ({ default: () => <p>Pagina registro</p> }))
vi.mock('./ForgotPassword', () => ({ default: () => <p>Pagina olvido</p> }))
vi.mock('./ResetPassword', () => ({ default: () => <p>Pagina restablecer</p> }))
vi.mock('./CertificateVerify', () => ({ default: () => <p>Pagina verificar</p> }))
vi.mock('./CodeEditor', () => ({ default: () => <p>Pagina editor</p> }))
vi.mock('./LessonDetail', () => ({ default: () => <p>Pagina leccion</p> }))
vi.mock('../components/ELODashboard', () => ({ default: () => null }))
vi.mock('../components/EloTracks', () => ({ default: () => null }))
vi.mock('../components/CodeQualityPanel', () => ({ default: () => null }))

import App from '../App'
import { useAuthStore } from '../stores/authStore'

const ruta = (slug: string, titulo: string, requiere: string | null) => ({
  slug,
  titulo,
  descripcion: `Descripcion de ${titulo}`,
  requiere,
  tracks: [],
  lecciones_total: 11,
  lecciones_completadas: 0,
})

const leccion = (id: number, title: string) => ({
  id,
  title,
  description: '',
  difficulty: 'beginner',
  category: 'python',
  track: 'track-1',
  order: id,
  estimated_duration: 10,
  progress: 0,
  status: 'not_started',
})

const track = (clave: string, title: string) => ({
  track: clave,
  title,
  lessons_total: 1,
  lessons_completed: 0,
  exercises_total: 1,
  exercises_completed: 0,
  capstone_slug: null,
  capstone_title: null,
  capstone_status: null,
  capstone_tests_passed: null,
  capstone_tests_total: null,
  certificate_unlocked: false,
})

const respuesta = (body: unknown, ok = true) => ({ ok, json: async () => body })

/** Simula la API con la ruta activa que se indique; el PUT la cambia. */
function mockApi(inicial: string | null) {
  let activa = inicial
  getMock.mockImplementation(async (url: string) => {
    if (url === '/users/me/route') return respuesta({ route: activa })
    if (url === '/routes') {
      return respuesta({
        rutas: [ruta('python', 'Python', null), ruta('analisis-datos', 'Python para ciencia de datos', 'python')],
        sugerida: 'analisis-datos',
      })
    }
    if (url.startsWith('/lessons?route=')) {
      return respuesta({
        route: activa,
        lessons: [leccion(1, `Leccion de ${activa}`)],
        antes_de_empezar: [],
      })
    }
    if (url === '/lessons') return respuesta([leccion(2, 'Leccion de cualquier ruta')])
    if (url === '/progress/track-status?route=python') {
      return respuesta([track('track-1', 'Track 1 · Python')])
    }
    if (url === '/progress/track-status') {
      return respuesta([track('track-1', 'Track 1 · Python'), track('track-6', 'Track 6 · MLOps')])
    }
    if (url === '/progress/recent-activity') return respuesta([])
    return respuesta({})
  })
  putMock.mockImplementation(async (_url: string, body: { route: string }) => {
    activa = body.route
    return respuesta({ route: activa })
  })
}

const abrir = (path: string) =>
  render(
    <MemoryRouter initialEntries={[path]}>
      <App />
    </MemoryRouter>
  )

const titulo = () => screen.findByRole('heading', { name: '¿Qué quieres estudiar?' })

describe('Rutas de estudio', () => {
  beforeEach(() => {
    getMock.mockReset()
    putMock.mockReset()
    useAuthStore.getState().setTokens('token', 'refresh')
  })

  it.each(['/dashboard', '/lessons'])('sin ruta, %s lleva a elegirla', async (path) => {
    mockApi(null)
    abrir(path)
    expect(await titulo()).toBeInTheDocument()
  })

  it.each([
    ['/login', 'Pagina login'],
    ['/register', 'Pagina registro'],
    ['/forgot-password', 'Pagina olvido'],
    ['/reset-password', 'Pagina restablecer'],
    ['/verify/abc', 'Pagina verificar'],
    ['/editor', 'Pagina editor'],
  ])('%s no redirige ni consulta la ruta', async (path, texto) => {
    mockApi(null)
    abrir(path)
    expect(await screen.findByText(texto)).toBeInTheDocument()
    expect(getMock).not.toHaveBeenCalledWith('/users/me/route')
  })

  it.each([
    ['respuesta de error', () => Promise.resolve(respuesta({ detail: 'x' }, false))],
    ['fallo de red', () => Promise.reject(new Error('red'))],
    ['forma inesperada', () => Promise.resolve(respuesta({}))],
  ])('no redirige si la consulta de la ruta da %s', async (_caso, fallo) => {
    mockApi(null)
    const base = getMock.getMockImplementation()!
    getMock.mockImplementation((url: string) => (url === '/users/me/route' ? fallo() : base(url)))
    abrir('/lessons')
    expect(await screen.findByText('Leccion de cualquier ruta')).toBeInTheDocument()
    expect(screen.queryByText('¿Qué quieres estudiar?')).not.toBeInTheDocument()
  })

  it('una leccion se abre sin redirigir aunque no haya ruta', async () => {
    mockApi(null)
    abrir('/lessons/3')
    expect(await screen.findByText('Pagina leccion')).toBeInTheDocument()
    expect(screen.queryByText('¿Qué quieres estudiar?')).not.toBeInTheDocument()
  })

  it('sin sesion no consulta la ruta', async () => {
    useAuthStore.setState({ accessToken: null, isAuthenticated: false })
    mockApi(null)
    abrir('/lessons')
    expect(await screen.findByText('Leccion de cualquier ruta')).toBeInTheDocument()
    expect(getMock).not.toHaveBeenCalledWith('/users/me/route')
  })

  it('las tarjetas muestran requisito y sugerencia; cambiar de ruta guarda y recarga', async () => {
    const user = userEvent.setup()
    mockApi('python')
    abrir('/lessons')

    expect(await screen.findByRole('heading', { name: 'Leccion de python' })).toBeInTheDocument()
    await user.click(screen.getByRole('link', { name: 'Cambiar ruta' }))
    await titulo()

    const tarjeta = await screen.findByRole('article', { name: 'Python para ciencia de datos' })
    expect(tarjeta).toHaveTextContent('11 lecciones')
    expect(tarjeta).toHaveTextContent('Requiere: Python')
    expect(tarjeta).toHaveTextContent('Sugerida para ti')

    await user.click(screen.getByRole('button', { name: 'Elegir Python para ciencia de datos' }))

    expect(putMock).toHaveBeenCalledWith('/users/me/route', { route: 'analisis-datos' })
    expect(await screen.findByRole('heading', { name: 'Leccion de analisis-datos' })).toBeInTheDocument()
    expect(getMock).toHaveBeenCalledWith('/lessons?route=analisis-datos')
  })

  it('si falla el PUT no navega, muestra el error y deja volver a elegir', async () => {
    const user = userEvent.setup()
    mockApi('python')
    putMock.mockResolvedValueOnce(respuesta({ detail: 'x' }, false))
    abrir('/elige-ruta')

    const boton = await screen.findByRole('button', { name: 'Elegir Python para ciencia de datos' })
    await user.click(boton)

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos guardar tu ruta')
    expect(screen.getByRole('heading', { name: '¿Qué quieres estudiar?' })).toBeInTheDocument()
    expect(getMock).not.toHaveBeenCalledWith(expect.stringMatching(/^\/lessons/))
    expect(screen.queryByRole('button', { name: 'Reintentar' })).not.toBeInTheDocument()

    expect(boton).toBeEnabled()
    await user.click(boton)
    expect(await screen.findByRole('heading', { name: 'Leccion de analisis-datos' })).toBeInTheDocument()
  })

  it('si fallan las rutas avisa y "Reintentar" las vuelve a pedir', async () => {
    const user = userEvent.setup()
    mockApi('python')
    const base = getMock.getMockImplementation()!
    let fallos = 1
    getMock.mockImplementation((url: string) =>
      url === '/routes' && fallos-- > 0 ? Promise.resolve(respuesta({}, false)) : base(url)
    )
    abrir('/elige-ruta')

    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos cargar las rutas')
    expect(screen.queryByRole('article')).not.toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Reintentar' }))

    expect(await screen.findByRole('article', { name: 'Python' })).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('sin sesion, /elige-ruta lleva a /login sin consultar las rutas', async () => {
    useAuthStore.setState({ accessToken: null, isAuthenticated: false })
    mockApi(null)
    abrir('/elige-ruta')
    expect(await screen.findByText('Pagina login')).toBeInTheDocument()
    expect(getMock).not.toHaveBeenCalled()
  })

  it('el Dashboard filtra por la ruta y permite ver todos los tracks', async () => {
    const user = userEvent.setup()
    mockApi('python')
    abrir('/dashboard')

    expect(await screen.findByText('Leccion de python')).toBeInTheDocument()
    expect(screen.queryByText('Leccion de cualquier ruta')).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Cambiar' })).toHaveAttribute('href', '/elige-ruta')
    expect(screen.getByText(/Ruta:/)).toHaveTextContent('Ruta: Python')
    expect(screen.getByText('Track 1 · Python')).toBeInTheDocument()
    expect(screen.queryByText('Track 6 · MLOps')).not.toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Ver todos los tracks' }))
    expect(await screen.findByText('Track 6 · MLOps')).toBeInTheDocument()

    await user.click(screen.getByRole('button', { name: 'Ver solo mi ruta' }))
    expect(screen.queryByText('Track 6 · MLOps')).not.toBeInTheDocument()
  })
})
