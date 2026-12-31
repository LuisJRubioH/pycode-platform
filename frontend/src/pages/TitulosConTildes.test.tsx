import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import CapstoneDetail from './CapstoneDetail'
import Competencies from './Competencies'

const getMock = vi.fn()
vi.mock('../services/api', () => ({
  api: { get: (...args: unknown[]) => getMock(...args), post: vi.fn() },
}))
vi.mock('../sandbox/PyodideSandbox', () => ({ getSandbox: vi.fn() }))

const capstone = (track: string) => ({
  id: 1,
  slug: track,
  track,
  title: 'Capstone',
  short_description: '',
  description: '',
  requirements: [],
  starter_files: [],
  tests_total: 0,
  estimated_hours: 1,
  difficulty: 'advanced',
  order_index: 1,
})

const competencia = (category: string) => ({
  category,
  lessons_total: 1,
  lessons_completed: 0,
  exercises_total: 1,
  exercises_completed: 0,
  lessons: [],
})

describe('Titulos de los tracks con tildes', () => {
  it.each([
    ['track-2', 'Track 2 · Python para ciencia de datos'],
    ['track-3', 'Track 3 · ML Clásico'],
  ])('CapstoneDetail muestra %s', async (track, titulo) => {
    getMock.mockImplementation(async (path: string) =>
      path.endsWith('/my-submission')
        ? { ok: false, status: 404, json: async () => ({}) }
        : { ok: true, json: async () => capstone(track) }
    )
    render(
      <MemoryRouter initialEntries={[`/capstones/${track}`]}>
        <Routes>
          <Route path="/capstones/:slug" element={<CapstoneDetail />} />
        </Routes>
      </MemoryRouter>
    )
    expect(await screen.findByText(`${titulo} · Capstone`)).toBeInTheDocument()
  })

  it('Competencias usa las tildes en tracks y categorias', async () => {
    getMock.mockResolvedValue({
      ok: true,
      json: async () => [competencia('algoritmos'), competencia('numpy')],
    })
    render(
      <MemoryRouter>
        <Competencies />
      </MemoryRouter>
    )
    expect(
      await screen.findByRole('heading', { name: 'Track 2 · Python para ciencia de datos' })
    ).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Algoritmos y pseudocódigo' })).toBeInTheDocument()
    expect(screen.getByText(/Algoritmos, pseudocódigo y trazas/)).toBeInTheDocument()
  })
})
