import { describe, it, expect, beforeEach, vi, afterEach } from 'vitest'
import { render, screen, fireEvent, act, within } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import BotonTema from '../components/BotonTema'
import Home from './Home'
import Login from './Login'
import { iniciarTema, useTemaStore, CLAVE_MODO } from '../stores/temaStore'
import { temaElegido, temaPorModo, CLAVE_TEMA } from '../editor/temas'

function simularSistema({ oscuro = false, sinMovimiento = false } = {}) {
  vi.stubGlobal('matchMedia', (consulta: string) => ({
    matches: consulta.includes('color-scheme') ? oscuro : sinMovimiento,
    media: consulta,
    addEventListener: () => {},
    removeEventListener: () => {},
  }))
}

const pintar = (ui: React.ReactElement) => render(<MemoryRouter>{ui}</MemoryRouter>)

beforeEach(() => {
  localStorage.clear()
  document.documentElement.classList.remove('dark')
  useTemaStore.setState({ modo: 'claro' })
  simularSistema()
})

afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
})

describe('modo claro y oscuro', () => {
  it('el interruptor cambia la clase .dark y guarda la eleccion', () => {
    pintar(<BotonTema />)
    fireEvent.click(screen.getByRole('button', { name: 'Cambiar a modo oscuro' }))
    expect(document.documentElement).toHaveClass('dark')
    expect(localStorage.getItem(CLAVE_MODO)).toBe('oscuro')
    fireEvent.click(screen.getByRole('button', { name: 'Cambiar a modo claro' }))
    expect(document.documentElement).not.toHaveClass('dark')
    expect(localStorage.getItem(CLAVE_MODO)).toBe('claro')
  })

  it('sin eleccion guardada sigue al sistema, y con ella la respeta', () => {
    simularSistema({ oscuro: true })
    iniciarTema()()
    expect(document.documentElement).toHaveClass('dark')
    localStorage.setItem(CLAVE_MODO, 'claro')
    iniciarTema()()
    expect(document.documentElement).not.toHaveClass('dark')
  })

  it('el editor acompana al modo solo si no se eligio tema', () => {
    expect(temaElegido()).toBeNull()
    expect(temaPorModo('claro')).toBe('pycode-claro')
    expect(temaPorModo('oscuro')).toBe('pycode-one-dark')
    localStorage.setItem(CLAVE_TEMA, 'pycode-dracula')
    expect(temaElegido()).toBe('pycode-dracula')
  })
})

describe('portada', () => {
  it('abre el menu movil', () => {
    pintar(<Home />)
    fireEvent.click(screen.getByRole('button', { name: 'Abrir menú' }))
    const menu = screen.getByTestId('menu-movil')
    expect(within(menu).getByRole('link', { name: 'Entrar' })).toBeInTheDocument()
  })

  it('muestra las 5 rutas', () => {
    pintar(<Home />)
    const tabla = screen.getByRole('table', { name: 'Rutas de estudio' })
    expect(within(tabla).getAllByRole('row')).toHaveLength(6)
    expect(tabla).toHaveTextContent('Lógica de programación y algoritmos')
    expect(tabla).toHaveTextContent('Ingeniería de IA')
  })

  it('en el puzzle la respuesta correcta es la C', () => {
    pintar(<Home />)
    fireEvent.click(screen.getByRole('button', { name: /^C\s*\[1, 2, 3\] 4$/ }))
    expect(screen.getByRole('status')).toHaveTextContent('Correcto')
  })

  it('las pestanas cambian solas, con flechas y se pueden pausar', () => {
    vi.useFakeTimers()
    pintar(<Home />)
    const pestana = (nombre: string) => screen.getByRole('tab', { name: nombre })
    act(() => void vi.advanceTimersByTime(9000))
    expect(pestana('Datos y gráficas')).toHaveAttribute('aria-selected', 'true')
    fireEvent.keyDown(pestana('Datos y gráficas'), { key: 'ArrowRight' })
    expect(pestana('Machine Learning')).toHaveAttribute('aria-selected', 'true')
    expect(screen.getByRole('button', { name: 'Reanudar el cambio automático' })).toBeInTheDocument()
    act(() => void vi.advanceTimersByTime(20000))
    expect(pestana('Machine Learning')).toHaveAttribute('aria-selected', 'true')
  })

  it('con movimiento reducido el titulo y las pestanas no cambian', () => {
    vi.useFakeTimers()
    simularSistema({ sinMovimiento: true })
    pintar(<Home />)
    act(() => void vi.advanceTimersByTime(30000))
    const titulo = screen.getByRole('heading', { level: 1 })
    expect(titulo).not.toHaveTextContent('A programar se aprende programando.')
    expect(screen.getByRole('tab', { name: 'Básico' })).toHaveAttribute('aria-selected', 'true')
  })
})

describe('acceso', () => {
  it.each(['claro', 'oscuro'] as const)('Entrar se pinta en modo %s', (modo) => {
    useTemaStore.setState({ modo })
    pintar(<Login />)
    expect(screen.getByLabelText('Email')).toHaveClass('input')
    expect(screen.getByRole('button', { name: 'Iniciar Sesión' })).toHaveClass('btn-primary')
  })
})
