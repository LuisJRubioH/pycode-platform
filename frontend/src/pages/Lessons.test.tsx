import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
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

  it('la barra de la tarjeta llega a 100% cuando la lección está completada', async () => {
    mockLessons([{ ...baseLesson, progress: 100, status: 'completed' }])

    render(
      <MemoryRouter>
        <Lessons />
      </MemoryRouter>
    )

    // El título aparece cuando terminó de cargar.
    await screen.findByText('Pandas esencial')

    // La barra de la tarjeta usa width inline = `${progress}%`.
    const bar = document.querySelector<HTMLElement>(
      '.bg-primary-600[style*="width"]'
    )
    expect(bar).not.toBeNull()
    expect(bar!.style.width).toBe('100%')

    // Badge "Hecho" visible.
    expect(screen.getByText('Hecho')).toBeInTheDocument()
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

    await screen.findByText('Pandas esencial')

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

  it('pide solo la ruta y la pinta por tracks, en orden', async () => {
    mockRuta([])
    renderConRuta()

    await screen.findByRole('heading', { name: 'Ruta: Python' })
    expect(getMock).toHaveBeenCalledWith('/lessons?route=python')
    expect(getMock).not.toHaveBeenCalledWith('/lessons')

    // Los de nivel 2 son los bloques y los de nivel 3 las tarjetas, en orden.
    const titulos = Array.from(document.querySelectorAll('details h2, details h3'))
    expect(titulos.map((h) => h.textContent)).toEqual([
      'Track 0 · Fundamentos',
      'Que es un algoritmo',
      'Track 1 · Python',
      'Primera de Python',
      'Segunda de Python',
    ])
    expect(screen.getByText('Opcional')).toBeInTheDocument()
    expect(screen.getByText(/Has completado 0 de 3 lecciones/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Cambiar ruta' })).toHaveAttribute('href', '/elige-ruta')
    expect(screen.getByRole('link', { name: 'Explorar otras rutas' })).toBeInTheDocument()
    expect(screen.queryByText('Antes de empezar')).not.toBeInTheDocument()
  })

  it('muestra "Antes de empezar" con el estado y el buscador no sale de la ruta', async () => {
    mockRuta([leccionRuta({ id: 9, title: 'Comprensiones', status: 'completed', progress: 100 })])
    renderConRuta()

    const bloque = await screen.findByRole('region', { name: 'Antes de empezar' })
    expect(bloque).toHaveTextContent('Comprensiones')
    expect(bloque).toHaveTextContent('Hecho')

    await userEvent.type(screen.getByPlaceholderText(/Buscar/), 'Comprensiones')
    expect(screen.getByText('No hay lecciones que coincidan con la búsqueda.')).toBeInTheDocument()
  })

  const bloques = () => Array.from(document.querySelectorAll('details'))
  const tarjetas = () =>
    Array.from(document.querySelectorAll('details h3')).map((h) => h.textContent)
  const TODAS = ['Que es un algoritmo', 'Primera de Python', 'Segunda de Python']

  it('los bloques empiezan abiertos y uno plegado se abre al filtrar', async () => {
    mockRuta([])
    renderConRuta()
    await screen.findByRole('heading', { name: 'Ruta: Python' })
    expect(bloques().map((b) => b.open)).toEqual([true, true])

    await userEvent.click(screen.getByRole('heading', { name: 'Track 1 · Python' }))
    expect(bloques().map((b) => b.open)).toEqual([true, false])

    const buscador = screen.getByPlaceholderText(/Buscar/)
    await userEvent.type(buscador, 'Primera')
    expect(tarjetas()).toEqual(['Primera de Python'])
    expect(bloques().map((b) => b.open)).toEqual([true])

    // Sin filtro vuelve a como lo dejo el usuario.
    await userEvent.clear(buscador)
    expect(bloques().map((b) => b.open)).toEqual([true, false])
  })

  it.each([
    ['nivel', 'beginner', ['Que es un algoritmo']],
    ['categoria', 'algoritmos', ['Que es un algoritmo']],
    ['nivel', 'intermediate', ['Primera de Python', 'Segunda de Python']],
    ['categoria', 'data-science', ['Primera de Python', 'Segunda de Python']],
  ])('el filtro de %s (%s) recorta las tarjetas y abre los bloques', async (filtro, valor, quedan) => {
    mockRuta([])
    renderConRuta()
    await screen.findByRole('heading', { name: 'Ruta: Python' })
    expect(tarjetas()).toEqual(TODAS)
    for (const nombre of ['Track 0 · Fundamentos', 'Track 1 · Python']) {
      await userEvent.click(screen.getByRole('heading', { name: nombre }))
    }
    expect(bloques().map((b) => b.open)).toEqual([false, false])

    const [nivel, categoria] = screen.getAllByRole('combobox')
    await userEvent.selectOptions(filtro === 'nivel' ? nivel : categoria, valor)

    expect(tarjetas()).toEqual(quedan)
    expect(bloques().every((b) => b.open)).toBe(true)
  })
})
