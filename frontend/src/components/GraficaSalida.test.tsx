import { fireEvent, render, screen } from '@testing-library/react'
import { expect, it, vi } from 'vitest'
import GraficaSalida from './GraficaSalida'

it('abre la grafica en grande, deja descargarla y Escape no llega al editor', () => {
  const abrir = vi.fn()
  HTMLDialogElement.prototype.showModal = abrir
  const fuera = vi.fn()
  window.addEventListener('keydown', fuera)
  const { container } = render(<GraficaSalida png="abc" numero={2} />)

  fireEvent.click(screen.getByRole('button', { name: 'Ampliar la gráfica 2' }))
  expect(abrir).toHaveBeenCalledOnce()

  const enlace = container.querySelector('a[download]')
  expect(enlace?.getAttribute('download')).toBe('grafica-2.png')
  expect(enlace?.getAttribute('href')).toBe('data:image/png;base64,abc')

  fireEvent.keyDown(container.querySelector('dialog')!, { key: 'Escape' })
  expect(fuera).not.toHaveBeenCalled()
  window.removeEventListener('keydown', fuera)
})
