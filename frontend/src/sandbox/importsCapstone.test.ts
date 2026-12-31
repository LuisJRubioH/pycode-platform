import { describe, expect, it } from 'vitest'
import { codigoConImports } from './importsCapstone'

describe('codigoConImports', () => {
  it('deja fuera los archivos que no son Python y no junta los que lo son', () => {
    const trozos = codigoConImports(
      [
        { path: 'analisis.py', content: 'import pandas' },
        { path: 'conclusiones.md', content: '# Conclusiones' },
        { path: 'datos.csv', content: 'a;b\n1;2' },
        { path: 'otro.py', content: 'def roto(:' },
      ],
      [{ code: 'import analisis' }],
    )
    expect(trozos).toEqual(['import pandas', 'def roto(:', 'import analisis'])
  })
})
