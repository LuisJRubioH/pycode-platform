/** Formas de GET /api/v1/referencia y /referencia/{tema}. */

export interface EntradaIndice {
  slug: string
  titulo: string
  tipo: string
}

export interface TemaIndice {
  tema: string
  titulo: string
  bloque: string
  grupos: { titulo: string; entradas: EntradaIndice[] }[]
}

export interface Entrada extends EntradaIndice {
  firma: string
  resumen: string
  parametros: { nombre: string; explicacion: string }[]
  devuelve: string
  desde: string
  costo: string
  ejemplos: { titulo: string; codigo: string; salida: string }[]
  notas: string[]
  ver_tambien: string[]
  usado_en: { tipo: string; slug: string; titulo: string }[]
  /** Ejercicio que se comprueba en la misma pagina. */
  ejercicio?: { inicial: string; tests: string }
}

export interface Tema {
  tema: { slug: string; titulo: string; resumen: string }
  entradas: Entrada[]
}

export const TIPOS: Record<string, string> = {
  concepto: 'Concepto',
  operacion: 'Operación',
  metodo: 'Método',
  funcion: 'Función',
  relacionado: 'Relacionado',
  patron: 'Patrón',
  error: 'Errores',
  ejercicio: 'Ejercicio',
  sintaxis: 'Sintaxis',
}

export const rutaEntrada = (tema: string, slug: string) => `/referencia/${tema}/${slug}`
