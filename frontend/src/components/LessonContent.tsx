import React from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { AlertTriangle, ListChecks, Play, Target } from 'lucide-react'
import Markdown from './Markdown'
import { AccionBloque } from './accionBloque'
import { conDesde, leerDesde } from '../services/volver'
import {
  ejemplosPython,
  idEjemplo,
  lineasPython,
  urlEditor,
  type EstadoEjemplo,
} from '../services/ejemplos'
import { type Seccion, type TipoSeccion, useSeccionVisible } from './lessonSecciones'

const ESTILO: Record<TipoSeccion, { caja: string; icono: React.ReactNode }> = {
  objetivo: {
    caja: 'rounded-xl border-l-4 border-principal bg-superficie-2 px-5 py-1',
    icono: <Target className="h-5 w-5 text-enlace" aria-hidden />,
  },
  errores: {
    caja: 'rounded-xl border-l-4 border-error bg-error-fondo px-5 py-1',
    icono: <AlertTriangle className="h-5 w-5 text-error" aria-hidden />,
  },
  resumen: {
    caja: 'rounded-xl border-l-4 border-exito bg-exito-fondo px-5 py-1',
    icono: <ListChecks className="h-5 w-5 text-exito" aria-hidden />,
  },
  normal: { caja: '', icono: null },
}

/** "Probar en el editor" bajo cada bloque Python; `base` numera a traves de las partes. */
const ConEjemplos: React.FC<{
  leccionId: number
  titulo: string
  base: number
  texto: string
  children: React.ReactNode
}> = ({ leccionId, titulo, base, texto, children }) => {
  const lineas = lineasPython(texto)
  const codigos = ejemplosPython(texto)
  const [params] = useSearchParams()
  const desde = leerDesde(params)?.ruta ?? null
  const accion = (linea: number) => {
    const i = lineas.indexOf(linea)
    if (i < 0) return null
    const n = base + i
    const estado: EstadoEjemplo = { ejemplo: { codigo: codigos[i], titulo } }
    return {
      id: idEjemplo(n),
      contenido: (
        <Link
          to={conDesde(urlEditor({ tipo: 'leccion', id: leccionId, n }), desde)}
          state={estado}
          className="btn-secondary mt-2 gap-2"
        >
          <Play className="h-4 w-4" aria-hidden="true" />
          Probar en el editor
        </Link>
      ),
    }
  }
  return <AccionBloque.Provider value={accion}>{children}</AccionBloque.Provider>
}

/** El contenido de la leccion, una `<section>` con ancla por cada `##`. */
export const LessonSections: React.FC<{
  leccionId: number
  titulo: string
  intro: string
  secciones: Seccion[]
  /** Lo que va al final de cada seccion: sus practicas. */
  alFinal?: (id: string) => React.ReactNode
}> = ({ leccionId, titulo, intro, secciones, alFinal }) => {
  // Cuantos ejemplos van antes de cada parte.
  const bases: number[] = []
  secciones.reduce((total, s) => {
    bases.push(total)
    return total + lineasPython(s.cuerpo).length
  }, lineasPython(intro).length)

  return (
    // Los diagramas pueden pasar del ancho del texto hasta el de la tarjeta.
    <div className="[container-type:inline-size]">
      <div className="mx-auto max-w-prose space-y-10 [--ancho-lleno:100cqw]">
        {intro && (
          <ConEjemplos leccionId={leccionId} titulo={titulo} base={0} texto={intro}>
            <Markdown>{intro}</Markdown>
          </ConEjemplos>
        )}
        {secciones.map((s, i) => (
          <section
            key={s.id}
            id={s.id}
            data-tipo={s.tipo}
            aria-labelledby={`${s.id}-titulo`}
            className={`scroll-mt-6 ${ESTILO[s.tipo].caja}`}
          >
            <h2
              id={`${s.id}-titulo`}
              className="mt-5 mb-3 flex items-center gap-2 text-2xl font-bold text-texto"
            >
              {ESTILO[s.tipo].icono}
              {s.titulo}
            </h2>
            <ConEjemplos leccionId={leccionId} titulo={titulo} base={bases[i]} texto={s.cuerpo}>
              <Markdown className="prose prose-slate">{s.cuerpo}</Markdown>
            </ConEjemplos>
            {alFinal?.(s.id)}
          </section>
        ))}
      </div>
    </div>
  )
}

interface EntradaIndice {
  id: string
  titulo: string
}

/** Indice con anclas: lateral y fijo en pantallas anchas, desplegable en moviles. */
export const LessonIndex: React.FC<{ entradas: EntradaIndice[] }> = ({ entradas }) => {
  const actual = useSeccionVisible(entradas.map((e) => e.id))

  const lista = (
    <ol className="space-y-1 text-sm">
      {entradas.map((e) => (
        <li key={e.id}>
          <a
            href={`#${e.id}`}
            aria-current={actual === e.id ? 'location' : undefined}
            className={`block rounded-md border-l-2 px-3 py-1.5 transition-colors ${
              actual === e.id
                ? 'border-principal bg-superficie-2 font-medium text-enlace'
                : 'border-transparent text-texto-suave hover:border-borde-control hover:text-texto'
            }`}
          >
            {e.titulo}
          </a>
        </li>
      ))}
    </ol>
  )

  return (
    <nav aria-label="Índice de la lección">
      <details className="card p-4 2xl:hidden">
        <summary className="cursor-pointer text-sm font-semibold text-texto">
          En esta lección ({entradas.length} secciones)
        </summary>
        <div className="mt-3">{lista}</div>
      </details>
      <div className="hidden 2xl:block sticky top-6">
        <p className="mb-2 px-3 text-xs font-semibold uppercase tracking-wide text-texto-suave">
          En esta lección
        </p>
        {lista}
      </div>
    </nav>
  )
}
