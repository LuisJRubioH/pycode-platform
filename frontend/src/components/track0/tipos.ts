/**
 * Tipos compartidos de los ejercicios de Track 0 (los que no se ejecutan).
 *
 * El contrato de un tipo de ejercicio es pequeño a propósito: recibe su `spec`
 * (el enunciado estructurado que manda el backend) y un par valor/onChange con
 * la respuesta del alumno. No sabe nada de HTTP ni de progreso: de eso se
 * ocupa `ExerciseRunner`, así que añadir un tipo es escribir un componente y
 * registrarlo en el mapa.
 */

/** Lo que el alumno ha respondido. Su forma depende del tipo. */
export type Respuesta = Record<string, unknown>

/** Dónde falla la respuesta, para marcarlo en la UI. */
export interface Detalle {
  fila?: number
  columna?: number
  linea?: number
  /** Hueco o fragmento que falla, en los tipos de diagrama. */
  posicion?: number
}

export interface PropsTipo<Spec = Record<string, unknown>> {
  spec: Spec
  valor: Respuesta
  onChange: (valor: Respuesta) => void
  /** Señalado por el backend tras un intento fallido. */
  detalle?: Detalle
  /** Ya aprobado: se deja ver, pero no se toca. */
  deshabilitado?: boolean
}

export interface SpecConDatos {
  /** Valor inicial de cada variable; un objeto es un registro. */
  valores?: Record<string, unknown>
  /** Lo que devuelve cada Leer, en orden. */
  entradas?: unknown[]
}

export interface SpecTraceTable extends SpecConDatos {
  pseudocodigo?: string
  /** Diagrama que se traza, cuando el ejercicio viene de la leccion 6. */
  nodos?: import('./Flowchart').NodoDiagrama[]
  columnas: string[]
  filas: { etiqueta: string; fijas?: (string | null)[] }[]
  ayuda?: string
}

export interface SpecPredictOutput extends SpecConDatos {
  pseudocodigo?: string
  diagrama?: unknown
  ayuda?: string
}

export interface SpecMcq {
  pregunta?: string
  pseudocodigo?: string
  opciones: string[]
}
