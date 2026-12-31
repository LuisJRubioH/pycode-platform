import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ChevronDown, ChevronRight } from 'lucide-react'
import { rutaEntrada, type TemaIndice } from './tipos'

interface Props {
  indice: TemaIndice[]
  tema?: string
  entrada?: string
  onElegir: () => void
}

const BOTON =
  'flex w-full items-center gap-2 rounded px-2 py-2 text-left hover:bg-superficie-2 focus-visible:outline focus-visible:outline-2 focus-visible:outline-principal'

/** Arbol bloque > tema > grupo > entrada. */
export default function PanelReferencia({ indice, tema, entrada, onElegir }: Props) {
  // Claves abiertas: `tema` para un tema y `tema/n` para su grupo n.
  const [abiertos, setAbiertos] = useState<Set<string>>(new Set())

  // La URL abre el panel en su entrada (enlaces desde fuera, Anterior/Siguiente).
  useEffect(() => {
    const actual = indice.find((t) => t.tema === tema)
    if (!actual) return
    const n = actual.grupos.findIndex((g) => g.entradas.some((e) => e.slug === entrada))
    setAbiertos((previos) => {
      const nuevos = new Set(previos).add(actual.tema)
      if (n >= 0) nuevos.add(`${actual.tema}/${n}`)
      return nuevos
    })
  }, [indice, tema, entrada])

  const alternar = (clave: string) =>
    setAbiertos((previos) => {
      const nuevos = new Set(previos)
      if (!nuevos.delete(clave)) nuevos.add(clave)
      return nuevos
    })

  const flecha = (abierto: boolean) => {
    const Icono = abierto ? ChevronDown : ChevronRight
    return <Icono aria-hidden="true" className="h-4 w-4 shrink-0 text-enlace" />
  }

  const bloques = [...new Set(indice.map((t) => t.bloque))].map(
    (bloque) => [bloque, indice.filter((t) => t.bloque === bloque)] as const
  )

  return (
    <div className="space-y-4 text-sm">
      {bloques.map(([bloque, temas], n) => (
        <section key={bloque}>
          <h2 id={`bloque-${n}`} className="mb-1 px-2 text-xs font-semibold text-texto-suave">
            {bloque}
          </h2>
        <ul className="space-y-1" aria-labelledby={`bloque-${n}`}>
          {temas.map((t) => (
            <li key={t.tema}>
              <button
                type="button"
                className={`${BOTON} font-medium text-texto`}
                aria-expanded={abiertos.has(t.tema)}
                onClick={() => alternar(t.tema)}
              >
                {flecha(abiertos.has(t.tema))}
                {t.titulo}
              </button>
              {abiertos.has(t.tema) && (
                <ul className="ml-4 border-l-2 border-info pl-2">
                  {t.grupos.map((grupo, n) => {
                    const clave = `${t.tema}/${n}`
                    return (
                      <li key={clave}>
                        <button
                          type="button"
                          className={`${BOTON} font-semibold text-texto`}
                          aria-expanded={abiertos.has(clave)}
                          onClick={() => alternar(clave)}
                        >
                          {flecha(abiertos.has(clave))}
                          <span>
                            {grupo.titulo}{' '}
                            <span className="font-normal text-texto-suave">
                              ({grupo.entradas.length})
                            </span>
                          </span>
                        </button>
                        {abiertos.has(clave) && (
                          <ul className="pb-1 pl-6">
                            {grupo.entradas.map((e) => {
                              const actual = t.tema === tema && e.slug === entrada
                              return (
                                <li key={e.slug}>
                                  <Link
                                    to={rutaEntrada(t.tema, e.slug)}
                                    aria-current={actual ? 'page' : undefined}
                                    onClick={onElegir}
                                    className={`block break-words rounded px-2 py-1.5 ${
                                      actual
                                        ? 'bg-info-fondo font-semibold text-info'
                                        : 'text-texto hover:bg-superficie-2'
                                    }`}
                                  >
                                    {e.titulo}
                                  </Link>
                                </li>
                              )
                            })}
                          </ul>
                        )}
                      </li>
                    )
                  })}
                </ul>
              )}
            </li>
          ))}
        </ul>
        </section>
      ))}
    </div>
  )
}
