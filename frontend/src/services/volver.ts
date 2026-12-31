/**
 * "Volver" generico: la URL de destino dice de donde se vino (`?desde=`). Asi
 * sirve tambien al recargar y al abrir en otra pestana.
 */

// Lista cerrada: `desde` viene de la URL y acaba en un enlace.
const ORIGENES: [RegExp, string][] = [
  [/^\/dashboard$/, 'Volver al Dashboard'],
  [/^\/competencias$/, 'Volver a Competencias'],
  [/^\/lessons\/\d+$/, 'Volver a la lección'],
  [/^\/puzzles$/, 'Volver al puzzle'],
  [/^\/interview$/, 'Volver al problema'],
  [/^\/referencia\/[a-z0-9-]+\/[a-z0-9-]+$/, 'Volver a la documentación'],
]

/** Anade `desde` a una ruta interna, antes de su `#ancla`. */
export function conDesde(destino: string, desde: string | null): string {
  if (!desde) return destino
  const [ruta, ancla] = destino.split('#')
  const union = ruta.includes('?') ? '&' : '?'
  return `${ruta}${union}desde=${encodeURIComponent(desde)}${ancla ? `#${ancla}` : ''}`
}

export function leerDesde(params: URLSearchParams): { ruta: string; texto: string } | null {
  const ruta = params.get('desde')
  const partes = /^(\/[a-z0-9/-]+)(\?[\w=&%.-]*)?(#[\w-]+)?$/i.exec(ruta ?? '')
  const origen = partes && ORIGENES.find(([patron]) => patron.test(partes[1]))
  return ruta && origen ? { ruta, texto: origen[1] } : null
}
