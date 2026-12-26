import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import Dashboard from './Dashboard'
import { RutaContext } from '../services/rutas'

const getMock = vi.fn()
vi.mock('../services/api', () => ({
  api: { get: (...args: unknown[]) => getMock(...args) },
}))
vi.mock('../components/ELODashboard', () => ({ default: () => null }))
vi.mock('../components/EloTracks', () => ({ default: () => null }))
vi.mock('../components/CodeQualityPanel', () => ({ default: () => null }))

const leccion = (title: string, track: string, status = 'not_started', progress = 0) => ({
  id: title,
  title,
  track,
  status,
  progress,
})

const rutas = {
  sugerida: null,
  rutas: [
    {
      slug: 'python',
      titulo: 'Python',
      tracks: [
        { track: 'track-0', titulo: 'T0', opcional: true },
        { track: 'track-1', titulo: 'T1', opcional: false },
      ],
    },
  ],
}

/** Titulos de "Proximas Lecciones", en el orden en que se ven. */
async function proximas(lecciones: ReturnType<typeof leccion>[], route: string | null = 'python') {
  getMock.mockImplementation(async (url: string) => {
    let body: unknown = []
    if (url === '/routes') body = rutas
    else if (url.startsWith('/lessons?route=')) body = { lessons: lecciones }
    else if (url === '/lessons') body = lecciones
    else if (url === '/progress/stats') body = {}
    return { ok: true, json: async () => body }
  })
  render(
    <MemoryRouter>
      <RutaContext.Provider value={route}>
        <Dashboard />
      </RutaContext.Provider>
    </MemoryRouter>
  )
  const titulo = await screen.findByRole('heading', { name: 'Próximas Lecciones' })
  const tarjeta = titulo.closest('.card') as HTMLElement
  return within(tarjeta)
    .queryAllByText(/^L\d/)
    .map((nodo) => nodo.textContent)
}

describe('Dashboard — Proximas Lecciones', () => {
  beforeEach(() => {
    getMock.mockReset()
  })

  it('un usuario nuevo ve primero el modulo opcional, en el orden de la ruta', async () => {
    expect(
      await proximas([
        leccion('L1', 'track-0'),
        leccion('L2', 'track-0'),
        leccion('L3', 'track-1'),
      ])
    ).toEqual(['L1', 'L2', 'L3'])
  })

  it.each(['python', null])(
    'con avance en un modulo obligatorio: en curso, obligatorias y opcionales (ruta %s)',
    async (route) => {
      expect(
        await proximas(
          [
            leccion('L1', 'track-0'),
            leccion('L2', 'track-1', 'completed', 100),
            leccion('L3', 'track-1'),
            leccion('L4', 'track-1', 'in_progress', 30),
          ],
          route
        )
      ).toEqual(['L4', 'L3', 'L1'])
    }
  )

  it('las opcionales en curso van antes que las no empezadas', async () => {
    expect(
      await proximas([
        leccion('L1', 'track-0'),
        leccion('L2', 'track-0', 'in_progress', 50),
        leccion('L3', 'track-1', 'completed', 100),
        leccion('L4', 'track-1'),
      ])
    ).toEqual(['L2', 'L4', 'L1'])
  })

  it('abrir una leccion sin resolver nada no manda las opcionales al final', async () => {
    expect(
      await proximas([
        leccion('L1', 'track-0'),
        leccion('L2', 'track-1'),
        leccion('L3', 'track-1', 'in_progress', 0),
      ])
    ).toEqual(['L3', 'L1', 'L2'])
  })
})
