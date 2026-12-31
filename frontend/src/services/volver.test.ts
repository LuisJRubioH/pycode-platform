import { describe, expect, it } from 'vitest'
import { conDesde, leerDesde } from './volver'

describe('volver', () => {
  it.each([
    ['/dashboard', 'Volver al Dashboard'],
    ['/competencias#competencia-funciones', 'Volver a Competencias'],
    ['/puzzles?puzzle=3&categoria=numpy', 'Volver al puzzle'],
    ['/interview?problema=9', 'Volver al problema'],
    ['/referencia/iteradores/ejercicio-iterador', 'Volver a la documentación'],
    ['/lessons/5?desde=%2Fcompetencias#ejercicio-2', 'Volver a la lección'],
  ])('%s va y vuelve por la URL', (desde, texto) => {
    const url = new URL(conDesde('/tutor', desde), 'http://x')
    expect(leerDesde(url.searchParams)).toEqual({ ruta: desde, texto })
  })

  it('pone el parametro antes del ancla', () => {
    expect(conDesde('/lessons/5#ejemplo-1', '/dashboard')).toBe(
      '/lessons/5?desde=%2Fdashboard#ejemplo-1'
    )
  })

  it.each(['https://malo.example', '//malo.example', 'javascript:alert(1)', '/login', '/lessons/x'])(
    'rechaza %s',
    (desde) => {
      expect(leerDesde(new URLSearchParams({ desde }))).toBeNull()
    }
  )
})
