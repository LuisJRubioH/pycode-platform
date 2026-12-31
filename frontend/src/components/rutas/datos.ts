import type { Ruta } from '../../services/rutas'

export interface LeccionResumen {
  id: number
  title: string
  description: string
  track?: string
  order?: number
  estimated_duration: number
  status: 'not_started' | 'in_progress' | 'completed'
}

export interface Curso {
  clave: string
  titulo: string
  opcional: boolean
  lecciones: LeccionResumen[]
}

const porOrden = (a: LeccionResumen, b: LeccionResumen) => (a.order ?? 0) - (b.order ?? 0)

/** Un curso por modulo de la ruta, en su orden; lo que no encaje va al final. */
export function cursos(ruta: Ruta, lecciones: LeccionResumen[]): Curso[] {
  const deLaRuta = new Set(ruta.tracks.map((t) => t.track))
  return [
    ...ruta.tracks.map((t) => ({
      clave: t.track,
      titulo: t.titulo.replace(/^Track \d+ · /, ''),
      opcional: t.opcional,
      lecciones: lecciones.filter((l) => l.track === t.track).sort(porOrden),
    })),
    {
      clave: 'otras',
      titulo: 'Otras lecciones de la ruta',
      opcional: false,
      lecciones: lecciones.filter((l) => !deLaRuta.has(l.track ?? '')).sort(porOrden),
    },
  ].filter((c) => c.lecciones.length > 0)
}

/** La leccion por la que seguir: la empezada o la primera pendiente; lo opcional, al final. */
export function siguiente(lista: Curso[]): LeccionResumen | undefined {
  const enOrden = [...lista.filter((c) => !c.opcional), ...lista.filter((c) => c.opcional)]
  const todas = enOrden.flatMap((c) => c.lecciones)
  return (
    todas.find((l) => l.status === 'in_progress') ?? todas.find((l) => l.status !== 'completed')
  )
}

// Sin tildes ni mayusculas.
export const plano = (texto: string) =>
  texto
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
