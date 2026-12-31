import type { Ruta } from '../../services/rutas'
import type { LeccionResumen } from './datos'

/** Lo que el panel comparte con la pagina de la derecha. */
export interface ContextoRutas {
  rutas: Ruta[]
  porRuta: Record<string, LeccionResumen[]>
  refrescar: () => void
}
