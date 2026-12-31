/** Datos de un diagrama de flujo (simbolos ISO 5807) y su geometria. */

export type Forma =
  | 'inicio'
  | 'fin'
  | 'proceso'
  | 'subproceso'
  | 'decision'
  | 'entrada'
  | 'salida'
  | 'conector'

export type Punto = [number, number]
type Lado = 'arriba' | 'abajo' | 'izq' | 'der'

export interface Nodo {
  forma: Forma
  texto: string
  x: number
  y: number
  w?: number
  h?: number
}

export interface Arista {
  de: string
  /** Nodo de destino; si la flecha acaba en el punto `llega`, no hace falta que exista. */
  a: string
  sale?: Lado
  entra?: Lado
  puntos?: Punto[]
  llega?: Punto
  sin_flecha?: boolean
  etiqueta?: string
  pos_etiqueta?: Punto
}

export interface Diagrama {
  id: string
  ancho: number
  alto: number
  titulo: string
  descripcion: string
  nodos: Record<string, Nodo>
  aristas: Arista[]
  /** Lineas sueltas con flecha. */
  lineas?: Punto[][]
  /** Lineas sueltas sin flecha, p. ej. las de un grafo. */
  trazos?: Punto[][]
  uniones?: Punto[]
  textos?: {
    x: number
    y: number
    texto: string
    ancla?: 'start' | 'middle' | 'end'
    peso?: number
    color?: string
    tam?: number
  }[]
}

const TAMANO: Record<Forma, Punto> = {
  inicio: [120, 44],
  fin: [120, 44],
  proceso: [220, 50],
  subproceso: [220, 50],
  decision: [230, 96],
  entrada: [210, 50],
  salida: [210, 50],
  conector: [40, 40],
}

export function tamano(n: Nodo): Punto {
  const [w, h] = TAMANO[n.forma]
  return [n.w ?? w, n.h ?? Math.max(h, 22 * n.texto.split('\n').length + 18)]
}

function ancla(n: Nodo, lado: Lado): Punto {
  const [w, h] = tamano(n)
  if (lado === 'arriba') return [n.x, n.y - h / 2]
  if (lado === 'abajo') return [n.x, n.y + h / 2]
  return [lado === 'izq' ? n.x - w / 2 : n.x + w / 2, n.y]
}

export function recorrido(a: Arista, nodos: Record<string, Nodo>): Punto[] {
  const fin = a.llega && !a.entra ? a.llega : ancla(nodos[a.a], a.entra ?? 'arriba')
  return [ancla(nodos[a.de], a.sale ?? 'abajo'), ...(a.puntos ?? []), fin]
}

/** Lo justo para dibujarlo sin romper la pagina. */
export function esDiagrama(d: unknown): d is Diagrama {
  if (!d || typeof d !== 'object') return false
  const { ancho, alto, titulo, descripcion, nodos, aristas } = d as Partial<Diagrama>
  const extras = d as Partial<Diagrama>
  return (
    Number(ancho) > 0 &&
    Number(alto) > 0 &&
    typeof titulo === 'string' &&
    typeof descripcion === 'string' &&
    !!nodos &&
    Object.values(nodos).every((n) => n && n.forma in TAMANO && typeof n.texto === 'string') &&
    Array.isArray(aristas) &&
    aristas.every((a) => a && a.de in nodos && (a.a in nodos || (!!a.llega && !a.entra))) &&
    [extras.lineas, extras.trazos, extras.uniones, extras.textos].every(
      (x) => x === undefined || Array.isArray(x)
    )
  )
}

export function leerDiagrama(json: string): Diagrama | null {
  try {
    const d: unknown = JSON.parse(json)
    return esDiagrama(d) ? d : null
  } catch {
    return null
  }
}

/** El diagrama en texto, para el tutor: que se ve y como se conecta. */
export function textoDeDiagrama(d: Diagrama): string {
  const nombre = (id: string) => d.nodos[id].texto.replace(/\n/g, ' ')
  // Las que acaban en un punto suelto no dicen nada fuera del dibujo.
  const flechas = d.aristas.filter((a) => a.a in d.nodos).map(
    (a) => `${nombre(a.de)} -> ${a.etiqueta ? `[${a.etiqueta}] ` : ''}${nombre(a.a)}`
  )
  return [`Diagrama de flujo: ${d.titulo}`, d.descripcion, ...flechas].join('\n')
}

/** Un valor como se escribe en el pseudocodigo de las lecciones. */
export function enPseudocodigo(v: unknown): string {
  if (v === null || v === undefined) return 'Nulo'
  if (typeof v === 'boolean') return v ? 'Verdadero' : 'Falso'
  if (Array.isArray(v)) return `[${v.map(enPseudocodigo).join(', ')}]`
  if (typeof v === 'object') {
    const campos = Object.entries(v).map(([k, x]) => `${k}: ${enPseudocodigo(x)}`)
    return `Registro(${campos.join(', ')})`
  }
  return typeof v === 'string' ? `"${v}"` : String(v)
}
