import { render } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import TextoConCodigo from './TextoConCodigo'

const pintar = (texto: string) => render(<TextoConCodigo>{texto}</TextoConCodigo>).container

describe('TextoConCodigo', () => {
  it('muestra como codigo lo que va entre comillas invertidas', () => {
    const c = pintar('`zip` empareja; `enumerate` numera.')

    expect([...c.querySelectorAll('code')].map((e) => e.textContent)).toEqual(['zip', 'enumerate'])
    expect(c.textContent).toBe('zip empareja; enumerate numera.')
  })

  it('no toca asteriscos ni una comilla suelta', () => {
    const texto = '3**2 + 4**2, *args y una ` suelta'
    const c = pintar(texto)

    expect(c.textContent).toBe(texto)
    expect(c.querySelector('code')).toBeNull()
  })
})
