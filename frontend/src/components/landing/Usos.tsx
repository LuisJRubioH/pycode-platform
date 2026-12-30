import React, { useEffect, useRef, useState } from 'react'
import { USOS } from './datos'
import GraficaVentas from './GraficaVentas'
import { useSinMovimiento } from './useSinMovimiento'
import { CONTENEDOR } from './estilos'

interface Props {
  pausado: boolean
  setPausado: (pausado: boolean) => void
}

const Usos: React.FC<Props> = ({ pausado, setPausado }) => {
  const [activo, setActivo] = useState(0)
  const sinMovimiento = useSinMovimiento()
  const pestanas = useRef<(HTMLButtonElement | null)[]>([])
  const uso = USOS[activo]

  useEffect(() => {
    if (pausado || sinMovimiento) return
    const ciclo = setInterval(() => setActivo((i) => (i + 1) % USOS.length), 9000)
    return () => clearInterval(ciclo)
  }, [pausado, sinMovimiento])

  const elegir = (i: number) => {
    setActivo(i)
    setPausado(true)
  }

  const alTeclear = (e: React.KeyboardEvent) => {
    const total = USOS.length
    const destino = {
      ArrowRight: (activo + 1) % total,
      ArrowLeft: (activo - 1 + total) % total,
      Home: 0,
      End: total - 1,
    }[e.key]
    if (destino === undefined) return
    e.preventDefault()
    elegir(destino)
    pestanas.current[destino]?.focus()
  }

  return (
    <section id="usos" aria-labelledby="usos-t" className={`${CONTENEDOR} pb-12 min-[861px]:pb-20`}>
      <div className="mb-5 flex flex-wrap items-end justify-between gap-x-6 gap-y-3">
        <div>
          <h2 id="usos-t" className="mb-1.5 text-[28px] font-extrabold tracking-tight min-[861px]:text-[32px]">
            Lo que vas a escribir
          </h2>
          <p className="text-texto-suave">
            El mismo Python, en tres rutas. La salida es la que da el código al ejecutarlo.
          </p>
        </div>
        {!sinMovimiento && (
        <button
          type="button"
          onClick={() => setPausado(!pausado)}
          aria-label={pausado ? 'Reanudar el cambio automático' : 'Pausar el cambio automático'}
          className="min-h-[44px] rounded-md border border-borde-control px-3.5 text-[15px] font-bold"
        >
          {pausado ? 'Reanudar' : 'Pausar'}
        </button>
        )}
      </div>

      <div
        role="tablist"
        aria-label="Usos de Python"
        onFocus={() => setPausado(true)}
        className="mb-3.5 flex flex-wrap gap-2"
      >
        {USOS.map((u, i) => (
          <button
            key={u.id}
            ref={(el) => (pestanas.current[i] = el)}
            type="button"
            role="tab"
            id={`pestana-${u.id}`}
            aria-selected={i === activo}
            aria-controls="panel-usos"
            tabIndex={i === activo ? 0 : -1}
            onClick={() => elegir(i)}
            onKeyDown={alTeclear}
            className={`min-h-[44px] rounded-md border-2 px-4 font-bold ${
              i === activo
                ? 'border-principal bg-principal text-sobre-principal'
                : 'border-borde-control hover:border-principal'
            }`}
          >
            {u.nombre}
          </button>
        ))}
      </div>

      <div
        role="tabpanel"
        id="panel-usos"
        aria-labelledby={`pestana-${uso.id}`}
        onFocus={() => setPausado(true)}
        className="grid overflow-hidden rounded-[10px] border border-linea min-[861px]:grid-cols-[1.25fr_1fr]"
      >
        <pre
          tabIndex={0}
          className="min-h-[220px] min-w-0 overflow-x-auto bg-tablero px-5 py-5 font-mono text-[15px] leading-7 text-texto-tablero focus-visible:-outline-offset-4"
        >
          {uso.codigo}
        </pre>
        <div className="flex min-w-0 flex-col gap-2.5 bg-superficie px-5 py-5">
          <p className="text-sm font-bold text-texto-suave">Salida, ruta {uso.ruta}</p>
          <pre className="whitespace-pre-wrap font-mono text-base">{uso.salida}</pre>
          {uso.grafica && <GraficaVentas />}
        </div>
      </div>
    </section>
  )
}

export default Usos
