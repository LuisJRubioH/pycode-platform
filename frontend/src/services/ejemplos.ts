/**
 * Los ejemplos que se pueden probar en el editor. La URL identifica el ejemplo
 * (no lleva el codigo): por eso sirve en otra pestana y al recargar, y de ella
 * sale tambien a donde volver.
 */

const APERTURA = /^```python\b/

/** Lineas (desde 1) donde abre cada bloque ```python de un Markdown. */
export function lineasPython(markdown: string): number[] {
  return bloques(markdown).map((b) => b.linea)
}

/** Codigo de cada bloque ```python, en orden. */
export function ejemplosPython(markdown: string): string[] {
  return bloques(markdown).map((b) => b.codigo)
}

function bloques(markdown: string): { linea: number; codigo: string }[] {
  const hallados: { linea: number; codigo: string }[] = []
  let abierto: { linea: number; python: boolean; lineas: string[] } | null = null
  markdown.split(/\r?\n/).forEach((texto, i) => {
    if (!/^```/.test(texto)) {
      abierto?.lineas.push(texto)
    } else if (!abierto) {
      abierto = { linea: i + 1, python: APERTURA.test(texto), lineas: [] }
    } else {
      if (abierto.python) {
        hallados.push({ linea: abierto.linea, codigo: abierto.lineas.join('\n') })
      }
      abierto = null
    }
  })
  return hallados
}

export type Origen =
  | { tipo: 'referencia'; tema: string; entrada: string; n: number }
  | { tipo: 'leccion'; id: number; n: number }

/**
 * El ejemplo viaja tambien en el estado del enlace: la pagina de origen ya lo
 * tiene, y pedir la leccion otra vez dejaba el editor vacio varios segundos.
 * En otra pestana no hay estado, y entonces se pide.
 */
export interface EstadoEjemplo {
  ejemplo: { codigo: string; titulo: string }
}

export function leerEstadoEjemplo(estado: unknown): EstadoEjemplo['ejemplo'] | null {
  const ejemplo = (estado as Partial<EstadoEjemplo> | null)?.ejemplo
  return typeof ejemplo?.codigo === 'string' && typeof ejemplo.titulo === 'string'
    ? ejemplo
    : null
}

export const idEjemplo = (n: number) => `ejemplo-${n}`

export function urlEditor(origen: Origen): string {
  const de =
    origen.tipo === 'referencia'
      ? `ref=${origen.tema}/${origen.entrada}`
      : `leccion=${origen.id}`
  return `/editor?${de}&ejemplo=${origen.n}`
}

export function urlOrigen(origen: Origen): string {
  const pagina =
    origen.tipo === 'referencia'
      ? `/referencia/${origen.tema}/${origen.entrada}`
      : `/lessons/${origen.id}`
  return `${pagina}#${idEjemplo(origen.n)}`
}

/** El origen que dice la URL del editor, o `null` si no viene de un ejemplo. */
export function leerOrigen(params: URLSearchParams): Origen | null {
  const numero = params.get('ejemplo')
  if (!numero || !/^\d+$/.test(numero)) return null
  const n = Number(numero)
  // Los slugs se validan porque acaban en la ruta de una peticion.
  const ref = /^([a-z0-9-]+)\/([a-z0-9_-]+)$/i.exec(params.get('ref') ?? '')
  if (ref) return { tipo: 'referencia', tema: ref[1], entrada: ref[2], n }
  const leccion = params.get('leccion')
  if (leccion && /^\d+$/.test(leccion)) return { tipo: 'leccion', id: Number(leccion), n }
  return null
}
