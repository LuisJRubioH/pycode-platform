import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { getRutas } from '../../services/rutas'
import { FilaRuta, RUTAS_PUBLICAS } from './datos'
import { CONTENEDOR, SECCION, TITULO } from './estilos'

const COLUMNAS = 'grid gap-0.5 min-[861px]:grid-cols-[1fr_2.4fr_1fr] min-[861px]:gap-6'

const Rutas: React.FC<{ conSesion: boolean }> = ({ conSesion }) => {
  const [rutas, setRutas] = useState<FilaRuta[]>(RUTAS_PUBLICAS)

  useEffect(() => {
    if (!conSesion) return
    let vigente = true
    void getRutas().then((r) => {
      if (vigente && r?.rutas.length) setRutas(r.rutas)
    })
    return () => {
      vigente = false
    }
  }, [conSesion])

  const requisito = (slug: string | null) =>
    slug ? `${rutas.find((r) => r.slug === slug)?.titulo ?? slug}.` : 'Nada.'

  return (
    <section id="rutas" className="scroll-mt-[72px] border-y border-linea bg-superficie">
      <div className={`${CONTENEDOR} ${SECCION}`}>
        <h2 className={`${TITULO} mb-2.5`}>Elige una ruta y ve solo lo tuyo</h2>
        <p className="mb-8 max-w-[640px] text-lg text-texto-suave">
          Cada ruta es un plan de estudios en orden. Al elegirla, ves solo sus lecciones, y puedes
          cambiarla sin perder tu avance.
        </p>
        <div role="table" aria-label="Rutas de estudio" className="border-t-2 border-texto">
          <div
            role="row"
            className={`${COLUMNAS} hidden border-b border-linea py-3 text-sm font-bold text-texto-suave min-[861px]:grid`}
          >
            <span role="columnheader">Ruta</span>
            <span role="columnheader">Qué estudias</span>
            <span role="columnheader">Antes necesitas</span>
          </div>
          {rutas.map((r) => (
            <div
              key={r.slug}
              role="row"
              className={`${COLUMNAS} relative items-baseline border-b border-linea py-4 ${
                conSesion ? 'hover:bg-superficie-2' : ''
              }`}
            >
              <span role="cell" className="text-[19px] font-extrabold">
                {conSesion ? (
                  <Link to="/elige-ruta" className="text-enlace after:absolute after:inset-0">
                    {r.titulo}
                  </Link>
                ) : (
                  r.titulo
                )}
              </span>
              <span role="cell">{r.descripcion}</span>
              <span role="cell" className="text-base text-texto-suave">
                <span className="min-[861px]:hidden">Antes necesitas: </span>
                {requisito(r.requiere)}
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

export default Rutas
