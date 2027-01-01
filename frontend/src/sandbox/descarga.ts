/** Librerias que el alumno reconoce; el resto son dependencias internas. */
const CONOCIDAS = ['numpy', 'pandas', 'matplotlib', 'scipy', 'scikit-learn', 'statsmodels', 'sympy']

/** Pasa el "Loading numpy, openblas, ..." de Pyodide a un aviso en espanol. */
export function textoDescarga(mensaje: string): string | null {
  const lista = /^Loading (.+)$/.exec(mensaje)?.[1]
  if (!lista) return null
  const paquetes = lista.split(', ')
  const nombres = CONOCIDAS.filter((c) => paquetes.includes(c))
  return `Descargando ${nombres.length ? nombres.join(', ') : 'librerías'}`
}
