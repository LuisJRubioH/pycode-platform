import { act, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import AvisoSandbox from './AvisoSandbox'
import { avisar } from '@/sandbox/avisos'

beforeEach(() => vi.useFakeTimers())
afterEach(() => {
  act(() => avisar(''))
  vi.useRealTimers()
})

it('dice que se descarga, cuenta los segundos y desaparece al terminar', () => {
  render(<AvisoSandbox consejo="o pulsa Detener" />)
  expect(screen.queryByRole('status')).toBeNull()

  act(() => avisar('Descargando matplotlib, scipy'))
  expect(screen.getByRole('status').textContent).toMatch(/Descargando matplotlib, scipy/)
  act(() => vi.advanceTimersByTime(12_000))
  expect(screen.getByText('12 s')).toBeTruthy()
  expect(screen.queryByText(/más de lo normal/)).toBeNull()

  act(() => vi.advanceTimersByTime(50_000))
  expect(screen.getByText(/más de lo normal.*o pulsa Detener/)).toBeTruthy()

  act(() => avisar(''))
  expect(screen.queryByRole('status')).toBeNull()
})
