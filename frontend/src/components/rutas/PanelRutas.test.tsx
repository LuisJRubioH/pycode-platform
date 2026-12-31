import { describe, expect, it, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import PanelRutas from './PanelRutas'

const ruta = (slug: string, titulo: string, tracks: [string, string, boolean][]) => ({
  slug,
  titulo,
  descripcion: '',
  requiere: null,
  tracks: tracks.map(([track, t, opcional]) => ({ track, titulo: t, opcional })),
  lecciones_total: 2,
  lecciones_completadas: 0,
})

const leccion = (id: number, title: string, track: string) => ({
  id,
  title,
  description: '',
  track,
  estimated_duration: 10,
  status: 'not_started' as const,
})

const RUTAS = [
  ruta('python', 'Python', [
    ['track-0', 'Track 0 · Fundamentos', true],
    ['track-1', 'Track 1 · Python', false],
  ]),
  ruta('logica', 'Lógica de programación', [['track-11', 'Track 11 · Algoritmos', false]]),
]

const POR_RUTA = {
  python: [leccion(1, 'Traza', 'track-0'), leccion(2, 'Índices', 'track-1')],
  logica: [leccion(3, 'Búsqueda binaria', 'track-11')],
}

function abrir(leccionActual?: number, onAbrirRuta = vi.fn()) {
  render(
    <MemoryRouter>
      <PanelRutas
        rutas={RUTAS}
        porRuta={POR_RUTA}
        activa="python"
        leccion={leccionActual}
        onAbrirRuta={onAbrirRuta}
        onBuscar={vi.fn()}
        onElegir={vi.fn()}
      />
    </MemoryRouter>
  )
  return onAbrirRuta
}

describe('PanelRutas', () => {
  it('abre solo la ruta activa y su curso obligatorio pendiente', () => {
    abrir()
    expect(screen.getByRole('link', { name: /Índices/ })).toHaveAttribute('href', '/lessons/2')
    expect(screen.queryByRole('link', { name: /Traza/ })).not.toBeInTheDocument()
    expect(screen.queryByRole('link', { name: /Búsqueda/ })).not.toBeInTheDocument()
  })

  it('abre la ruta de la leccion que se esta viendo, aunque no sea la activa', () => {
    abrir(3)
    expect(screen.getByRole('link', { name: /Búsqueda binaria/ })).toHaveAttribute(
      'aria-current',
      'page'
    )
  })

  it('una ruta nueva se despliega y pide sus lecciones', async () => {
    const onAbrirRuta = abrir()
    await userEvent.click(screen.getByRole('button', { name: /Lógica de programación/ }))
    expect(onAbrirRuta).toHaveBeenCalledWith('logica')
    // Con un solo curso no hay nivel intermedio.
    expect(screen.queryByRole('button', { name: /Algoritmos/ })).not.toBeInTheDocument()
    expect(screen.getByRole('link', { name: /Búsqueda binaria/ })).toBeInTheDocument()
  })

  it('busca sin tildes en todas las rutas', async () => {
    abrir()
    await userEvent.type(screen.getByLabelText('Buscar lección'), 'busqueda')
    expect(screen.getByRole('status')).toHaveTextContent('1 resultado')
    expect(screen.getByRole('link', { name: /Búsqueda binaria/ })).toHaveTextContent(
      'Lógica de programación'
    )
  })
})
