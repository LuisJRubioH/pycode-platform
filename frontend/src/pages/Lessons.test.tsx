import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import Lessons from './Lessons'
import { RutaContext } from '../services/rutas'

// Mock del servicio de API: Lessons.tsx llama api.get('/lessons').
const getMock = vi.fn()
vi.mock('../services/api', () => ({
  api: {
    get: (...args: unknown[]) => getMock(...args),
  },
}))

function mockLessons(rows: Array<Record<string, unknown>>) {
  getMock.mockResolvedValue({
    ok: true,
    json: async () => rows,
  })
}

const baseLesson = {
  id: 1,
  title: 'Pandas esencial',
  description: 'Series y DataFrames',
  difficulty: 'intermediate',
  category: 'data-science',
  estimated_duration: 20,
}

describe('Lessons — barra de progreso', () => {
  beforeEach(() => {
    getMock.mockReset()
  })

  it('propone seguir con la leccion empezada', async () => {
    mockLessons([
      { ...baseLesson, progress: 100, status: 'completed' },
      { ...baseLesson, id: 2, title: 'NumPy básico', progress: 0, status: 'not_started' },
      { ...baseLesson, id: 3, title: 'Matplotlib', progress: 40, status: 'in_progress' },
    ])

    render(
      <MemoryRouter>
        <Lessons />
      </MemoryRouter>
    )

    expect(await screen.findByRole('heading', { name: 'Matplotlib' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Continuar' })).toHaveAttribute('href', '/lessons/3')
  })

  it('el progreso general refleja completadas / totales', async () => {
    mockLessons([
      { ...baseLesson, id: 1, progress: 100, status: 'completed' },
      {
        ...baseLesson,
        id: 2,
        title: 'NumPy básico',
        progress: 0,
        status: 'not_started',
      },
    ])

    render(
      <MemoryRouter>
        <Lessons />
      </MemoryRouter>
    )

    await screen.findByRole('heading', { name: 'NumPy básico' })

    await waitFor(() => {
      // 1 de 2 completadas => 50%
      expect(screen.getByText('50%')).toBeInTheDocument()
    })
    expect(
      screen.getByText(/Has completado 1 de 2 lecciones/)
    ).toBeInTheDocument()
  })
})

const leccionRuta = (extra: Record<string, unknown>) => ({
  ...baseLesson,
  progress: 0,
  status: 'not_started',
  ...extra,
})

const rutaPython = {
  slug: 'python',
  titulo: 'Python',
  descripcion: 'Para quien empieza a programar.',
  requiere: null,
  tracks: [
    { track: 'track-0', titulo: 'Track 0 · Fundamentos', opcional: true },
    { track: 'track-1', titulo: 'Track 1 · Python', opcional: false },
  ],
  lecciones_total: 3,
  lecciones_completadas: 0,
}

function mockRuta(antes: unknown[]) {
  getMock.mockImplementation(async (url: string) => ({
    ok: true,
    json: async () =>
      url === '/routes'
        ? { rutas: [rutaPython], sugerida: null }
        : {
            route: 'python',
            lessons: [
              leccionRuta({ id: 3, title: 'Segunda de Python', track: 'track-1', order: 2 }),
              leccionRuta({ id: 2, title: 'Primera de Python', track: 'track-1', order: 1 }),
              leccionRuta({
                id: 1,
                title: 'Que es un algoritmo',
                track: 'track-0',
                order: -10,
                category: 'algoritmos',
                difficulty: 'beginner',
              }),
            ],
            antes_de_empezar: antes,
          },
  }))
}

function renderConRuta() {
  render(
    <MemoryRouter>
      <RutaContext.Provider value="python">
        <Lessons />
      </RutaContext.Provider>
    </MemoryRouter>
  )
}

describe('Lessons — ruta de estudio', () => {
  beforeEach(() => {
    getMock.mockReset()
  })

  it('pide solo la ruta y propone la primera obligatoria pendiente', async () => {
    mockRuta([])
    renderConRuta()

    await screen.findByRole('heading', { name: 'Ruta: Python' })
    expect(getMock).toHaveBeenCalledWith('/lessons?route=python')
    expect(getMock).not.toHaveBeenCalledWith('/lessons')
    expect(await screen.findByRole('link', { name: 'Comenzar' })).toHaveAttribute(
      'href',
      '/lessons/2'
    )
    expect(screen.getByText(/Has completado 0 de 3 lecciones/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Cambiar ruta' })).toHaveAttribute('href', '/elige-ruta')
    expect(screen.queryByText('Antes de empezar')).not.toBeInTheDocument()
  })

  it('muestra "Antes de empezar" con el estado', async () => {
    mockRuta([leccionRuta({ id: 9, title: 'Comprensiones', status: 'completed', progress: 100 })])
    renderConRuta()

    const bloque = await screen.findByRole('region', { name: 'Antes de empezar' })
    expect(bloque).toHaveTextContent('Comprensiones')
    expect(bloque).toHaveTextContent('Hecho')
  })
})
