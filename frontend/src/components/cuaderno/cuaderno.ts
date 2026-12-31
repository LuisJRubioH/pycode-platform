/** Celdas de un cuaderno en pantalla, y su descarga como `.ipynb`. */

export interface CeldaApi {
  id: string
  tipo: 'texto' | 'codigo'
  modo: 'fija' | 'completar'
  fuente: string
}

export interface CuadernoApi {
  slug: string
  titulo: string
  resumen: string
  celdas: CeldaApi[]
}

export interface Celda extends Omit<CeldaApi, 'modo'> {
  /** `propia`: la agrego el alumno, y es la unica que puede mover o borrar. */
  modo: CeldaApi['modo'] | 'propia'
}

export interface Resultado {
  estado: 'corriendo' | 'bien' | 'error'
  /** Orden de ejecucion, como el `[3]` de Jupyter. */
  numero?: number
  texto?: string
  valor?: string
  valorHtml?: string
  imagenes?: string[]
  error?: string
}

let creadas = 0
export function celdaNueva(tipo: Celda['tipo']): Celda {
  creadas += 1
  return { id: `propia-${Date.now().toString(36)}-${creadas}`, tipo, modo: 'propia', fuente: '' }
}

export function insertarTras(celdas: Celda[], id: string, nueva: Celda): Celda[] {
  const i = celdas.findIndex((c) => c.id === id)
  return [...celdas.slice(0, i + 1), nueva, ...celdas.slice(i + 1)]
}

export function mover(celdas: Celda[], id: string, salto: -1 | 1): Celda[] {
  const i = celdas.findIndex((c) => c.id === id)
  const j = i + salto
  if (i < 0 || j < 0 || j >= celdas.length) return celdas
  const copia = [...celdas]
  ;[copia[i], copia[j]] = [copia[j], copia[i]]
  return copia
}

/** El cuaderno con lo que escribio el alumno, sin salidas. Abre en Jupyter. */
export function aIpynb(titulo: string, resumen: string, celdas: Celda[]): string {
  const cells = celdas.map((c) => {
    const comun = {
      id: c.id,
      metadata: c.modo === 'completar' ? { tags: ['completar'] } : {},
      source: c.fuente.split(/(?<=\n)/),
    }
    return c.tipo === 'texto'
      ? { cell_type: 'markdown', ...comun }
      : { cell_type: 'code', execution_count: null, outputs: [], ...comun }
  })
  return JSON.stringify(
    {
      cells,
      metadata: {
        kernelspec: { display_name: 'Python 3', language: 'python', name: 'python3' },
        language_info: { name: 'python' },
        pycode: { titulo, resumen },
      },
      nbformat: 4,
      nbformat_minor: 5,
    },
    null,
    1,
  )
}
