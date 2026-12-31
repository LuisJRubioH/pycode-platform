import { Link, useLocation } from 'react-router-dom'
import { ArrowLeft, ArrowRight, Play } from 'lucide-react'
import Markdown from '../Markdown'
import EjercicioReferencia from './EjercicioReferencia'
import Texto from './Texto'
import { idEjemplo, urlEditor, type EstadoEjemplo } from '../../services/ejemplos'
import { conDesde } from '../../services/volver'
import { rutaEntrada, TIPOS, type Entrada, type Tema, type TemaIndice } from './tipos'

// Retos, puzzles y entrevistas aun no tienen pagina propia: se va a su lista.
const USOS: Record<string, { nombre: string; ruta: (slug: string) => string }> = {
  reto: { nombre: 'Reto', ruta: () => '/challenges' },
  puzzle: { nombre: 'Puzzle', ruta: () => '/puzzles' },
  entrevista: { nombre: 'Entrevista', ruta: () => '/interview' },
  proyecto: { nombre: 'Proyecto', ruta: (slug) => `/capstones/${slug}` },
}

interface Props {
  indice: TemaIndice
  tema: Tema
  entrada: Entrada
}

export default function EntradaReferencia({ indice, tema, entrada }: Props) {
  const { hash } = useLocation()
  const orden = indice.grupos.flatMap((g) => g.entradas)
  const posicion = orden.findIndex((e) => e.slug === entrada.slug)
  const anterior = orden[posicion - 1]
  const siguiente = orden[posicion + 1]
  const grupo = indice.grupos.find((g) => g.entradas.some((e) => e.slug === entrada.slug))
  const titulo = (slug: string) => tema.entradas.find((e) => e.slug === slug)?.titulo ?? slug

  const ejemplos = entrada.ejemplos.map((ejemplo, n) => (
    <section
      key={ejemplo.titulo}
      id={idEjemplo(n)}
      aria-label={ejemplo.titulo}
      className="scroll-mt-4 space-y-2"
    >
      <h2 className="font-semibold text-texto">{ejemplo.titulo}</h2>
      <Markdown className="min-w-0">{`\`\`\`python\n${ejemplo.codigo.trimEnd()}\n\`\`\``}</Markdown>
      <p className="text-xs font-semibold uppercase text-texto-suave">Salida</p>
      <pre className="overflow-x-auto rounded-lg bg-superficie-2 px-4 py-3 font-mono text-sm">
        {ejemplo.salida}
      </pre>
      <Link
        to={urlEditor({ tipo: 'referencia', tema: tema.tema.slug, entrada: entrada.slug, n })}
        state={
          { ejemplo: { codigo: ejemplo.codigo, titulo: entrada.titulo } } satisfies EstadoEjemplo
        }
        className="btn-secondary inline-flex items-center gap-2 text-sm"
      >
        <Play className="h-4 w-4" aria-hidden="true" />
        Probar en el editor
      </Link>
    </section>
  ))

  const notas = entrada.notas.length > 0 && (
    <section>
      <h2 className="mb-2 font-semibold text-texto">Notas</h2>
      <ul className="list-disc space-y-1 pl-5">
        {entrada.notas.map((nota) => (
          <li key={nota}>
            <Texto>{nota}</Texto>
          </li>
        ))}
      </ul>
    </section>
  )

  return (
    <article className="space-y-5">
      <header>
        <p className="text-sm text-texto-suave">
          Documentación › {tema.tema.titulo} › {grupo?.titulo}
        </p>
        <div className="mt-1 flex flex-wrap items-center gap-3">
          <h1 className="break-words text-2xl font-bold text-texto sm:text-3xl">
            {entrada.titulo}
          </h1>
          <span className="rounded-full bg-info-fondo px-2 py-0.5 text-xs font-semibold text-info">
            {TIPOS[entrada.tipo] ?? entrada.tipo}
          </span>
        </div>
      </header>

      {entrada.firma && (
        <pre className="overflow-x-auto rounded-lg border border-linea bg-superficie px-4 py-3 font-mono text-sm">
          {entrada.firma}
        </pre>
      )}
      <Texto>{entrada.resumen}</Texto>

      {entrada.parametros.length > 0 && (
        <div className="overflow-x-auto">
          <table className="w-full bg-superficie text-sm">
            <thead>
              <tr className="border-b border-borde-control text-left">
                <th className="px-3 py-2">Parámetro</th>
                <th className="px-3 py-2">Qué es</th>
              </tr>
            </thead>
            <tbody>
              {entrada.parametros.map((p) => (
                <tr key={p.nombre} className="border-b border-linea align-top">
                  <td className="px-3 py-2 font-mono">{p.nombre}</td>
                  <td className="px-3 py-2">
                    <Texto>{p.explicacion}</Texto>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <dl className="space-y-2 text-sm">
        {[
          ['Devuelve', entrada.devuelve],
          ['Costo', entrada.costo],
          ['Versión', entrada.desde],
        ].map(
          ([nombre, valor]) =>
            valor && (
              <div key={nombre} className="flex flex-wrap items-baseline gap-x-2">
                <dt className="font-semibold">{nombre}:</dt>
                <dd className="min-w-0">
                  <Texto>{valor}</Texto>
                </dd>
              </div>
            )
        )}
      </dl>

      {entrada.ejercicio ? (
        <EjercicioReferencia
          key={entrada.slug}
          tema={tema.tema.slug}
          slug={entrada.slug}
          {...entrada.ejercicio}
        />
      ) : entrada.tipo === 'ejercicio' ? (
        <>
          <Link
            to={conDesde('/editor', rutaEntrada(tema.tema.slug, entrada.slug))}
            className="btn-primary inline-flex items-center gap-2 text-sm"
          >
            <Play className="h-4 w-4" aria-hidden="true" />
            Resolver en el editor
          </Link>
          {/* Al volver del editor con la solucion, el ancla la encuentra abierta. */}
          <details key={entrada.slug} open={hash === `#${idEjemplo(0)}`} className="space-y-3">
            <summary className="cursor-pointer font-semibold text-enlace">Ver una solución</summary>
            {ejemplos}
            {notas}
          </details>
        </>
      ) : (
        <>
          {ejemplos}
          {notas}
        </>
      )}


      {entrada.usado_en.length > 0 && (
        <section>
          <h2 className="mb-2 font-semibold text-texto">Lo usan en PyCode</h2>
          <ul className="space-y-1 text-sm">
            {entrada.usado_en.map((uso) => (
              <li key={`${uso.tipo}-${uso.slug}`}>
                <span className="text-texto-suave">{USOS[uso.tipo]?.nombre ?? uso.tipo}: </span>
                <Link
                  to={USOS[uso.tipo]?.ruta(uso.slug) ?? '/challenges'}
                  className="text-enlace hover:underline"
                >
                  {uso.titulo}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      {entrada.ver_tambien.length > 0 && (
        <section>
          <h2 className="mb-2 font-semibold text-texto">Ver también</h2>
          <ul className="flex flex-wrap gap-2 text-sm">
            {entrada.ver_tambien.map((slug) => (
              <li key={slug}>
                <Link
                  to={rutaEntrada(tema.tema.slug, slug)}
                  className="rounded-full border border-borde-control bg-superficie px-3 py-1 hover:bg-info-fondo"
                >
                  {titulo(slug)}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      )}

      <nav
        aria-label="Anterior y siguiente"
        className="flex flex-wrap justify-between gap-3 border-t border-linea pt-4 text-sm"
      >
        {anterior ? (
          <Link to={rutaEntrada(tema.tema.slug, anterior.slug)} className="btn-secondary inline-flex items-center gap-2">
            <ArrowLeft className="h-4 w-4" aria-hidden="true" />
            Anterior: {anterior.titulo}
          </Link>
        ) : (
          <span />
        )}
        {siguiente && (
          <Link to={rutaEntrada(tema.tema.slug, siguiente.slug)} className="btn-secondary inline-flex items-center gap-2">
            Siguiente: {siguiente.titulo}
            <ArrowRight className="h-4 w-4" aria-hidden="true" />
          </Link>
        )}
      </nav>
    </article>
  )
}
