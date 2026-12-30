import { describe, expect, it } from 'vitest'
import { ejemplosPython, leerOrigen, urlEditor, urlOrigen, type Origen } from './ejemplos'

describe('ejemplos', () => {
  it('solo cuenta los bloques python y respeta los saltos de Windows', () => {
    const md = '```text\r\nno\r\n```\r\n```python\r\na = 1\r\n\r\nb = 2\r\n```\r\n```\r\nno\r\n```'
    expect(ejemplosPython(md)).toEqual(['a = 1\n\nb = 2'])
  })

  it.each<Origen>([
    { tipo: 'referencia', tema: 'diccionarios', entrada: 'get', n: 2 },
    { tipo: 'leccion', id: 7, n: 0 },
  ])('el origen $tipo va y vuelve por la URL', (origen) => {
    const url = new URL(urlEditor(origen), 'http://x')
    expect(leerOrigen(url.searchParams)).toEqual(origen)
    expect(urlOrigen(origen)).toContain(`#ejemplo-${origen.n}`)
  })

  it.each([
    '',
    'ejemplo=0',
    'ejemplo=x&leccion=1',
    'ejemplo=0&ref=../../users/me',
    'ejemplo=0&leccion=1/x',
  ])('rechaza "%s"', (query) => {
    expect(leerOrigen(new URLSearchParams(query))).toBeNull()
  })
})
