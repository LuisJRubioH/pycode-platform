import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

import Markdown from './Markdown'

describe('Markdown: imagenes de las lecciones', () => {
  it('muestra las imagenes de /lecciones/ dentro de una figura', () => {
    render(<Markdown>{'![Curva ROC](/lecciones/prueba/fig.png)'}</Markdown>)

    const [img, oscura] = screen.getAllByRole('img', { name: 'Curva ROC' })
    expect(img).toHaveAttribute('src', '/lecciones/prueba/fig.png')
    expect(img).toHaveAttribute('loading', 'lazy')
    expect(img).toHaveAttribute('decoding', 'async')
    expect(img.parentElement?.tagName).toBe('FIGURE')
    // <figure> dentro de <p> es HTML invalido y React lo avisa.
    expect(img.closest('p')).toBeNull()
    // Solo se ve una: la clara, o la oscura con el modo oscuro.
    expect(img).toHaveClass('dark:hidden')
    expect(oscura).toHaveAttribute('src', '/lecciones/prueba/fig_oscuro.png')
    expect(oscura).toHaveAttribute('loading', 'lazy')
    expect(oscura).toHaveClass('hidden', 'dark:block')
  })

  it('si la version oscura no carga, deja la clara en los dos modos', () => {
    render(<Markdown>{'![Curva ROC](/lecciones/prueba/fig.png)'}</Markdown>)
    fireEvent.error(screen.getAllByRole('img')[1])

    const img = screen.getByRole('img', { name: 'Curva ROC' })
    expect(img).toHaveAttribute('src', '/lecciones/prueba/fig.png')
    expect(img).not.toHaveClass('dark:hidden')
  })

  it.each([
    'https://otro.sitio/a.png',
    '//otro.sitio/lecciones/a.png',
    '/otra/a.png',
    '/lecciones/../a.png',
  ])('no carga %s: deja solo el texto alternativo', (src) => {
    const { container } = render(<Markdown>{`![x](${src})`}</Markdown>)

    expect(container.querySelector('img')).toBeNull()
    expect(screen.getByText('x')).toBeInTheDocument()
  })

  it('los parrafos sin imagen siguen siendo parrafos, sin avisos de React', () => {
    const error = vi.spyOn(console, 'error')
    render(<Markdown>{'Texto ![Fig](/lecciones/prueba/fig.png) seguido\n\nOtro parrafo'}</Markdown>)

    expect(screen.getByText('Otro parrafo').tagName).toBe('P')
    expect(error).not.toHaveBeenCalled()
    error.mockRestore()
  })
})
