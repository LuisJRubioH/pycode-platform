import React, { useId } from 'react'
import { type Diagrama, type Forma, type Punto, recorrido, tamano } from './diagrama'

// Relleno, borde y texto por forma, con los colores del tema.
const PROCESO = ['var(--superficie-2)', 'var(--borde-control)', 'var(--texto)']
const TERMINAL = ['var(--principal)', 'var(--principal)', 'var(--sobre-principal)']
const DATOS = ['var(--info-fondo)', 'var(--info)', 'var(--texto)']
const ESTILO: Record<Forma, string[]> = {
  inicio: TERMINAL,
  fin: TERMINAL,
  proceso: PROCESO,
  subproceso: PROCESO,
  conector: PROCESO,
  decision: ['var(--aviso-fondo)', 'var(--aviso)', 'var(--texto)'],
  entrada: DATOS,
  salida: DATOS,
}

const LINEA = 'var(--texto-suave)'
// Por debajo de esta escala la letra no se lee: el recuadro se desplaza.
const ESCALA_MINIMA = 0.85

const puntos = (lista: Punto[]) => lista.map(([x, y]) => `${x},${y}`).join(' ')

/**
 * Diagrama de flujo con posiciones dadas. Dibuja lo mismo que `render_svg` de
 * `diagrama_flujo.py`, el generador del contenido (DiagramaFlujo.test.tsx los
 * compara). `Flowchart` es otro: coloca solo sus nodos y admite huecos.
 */
const DiagramaFlujo: React.FC<{ diagrama: Diagrama }> = ({ diagrama: d }) => {
  // El mismo diagrama puede salir dos veces en la pagina (leccion y practica).
  const id = useId().replace(/\W/g, '')
  const linea = (lista: Punto[], key: string, flecha: boolean) => (
    <polyline
      key={key}
      points={puntos(lista)}
      fill="none"
      stroke={LINEA}
      strokeWidth={1.8}
      markerEnd={flecha ? `url(#f-${id})` : undefined}
    />
  )

  return (
    <div
      role="group"
      aria-label={d.titulo}
      // Con foco, las flechas del teclado lo desplazan si no cabe.
      tabIndex={0}
      className="not-prose relative left-1/2 my-6 -translate-x-1/2 overflow-x-auto rounded-lg border border-linea bg-superficie"
      // `--ancho-lleno`: lo que puede ocupar aunque el texto vaya mas estrecho.
      style={{ width: `min(${d.ancho + 2}px, var(--ancho-lleno, 100%))` }}
    >
      <svg
        xmlns="http://www.w3.org/2000/svg"
        viewBox={`0 0 ${d.ancho} ${d.alto}`}
        width={d.ancho}
        height={d.alto}
        role="img"
        aria-labelledby={`t-${id}`}
        aria-describedby={`d-${id}`}
        className="block h-auto w-full"
        style={{ minWidth: Math.round(d.ancho * ESCALA_MINIMA) }}
      >
        <title id={`t-${id}`}>{d.titulo}</title>
        <desc id={`d-${id}`}>{d.descripcion}</desc>
        <defs>
          <marker
            id={`f-${id}`}
            viewBox="0 0 10 10"
            refX="9"
            refY="5"
            markerWidth="7"
            markerHeight="7"
            orient="auto"
          >
            <path d="M0,0 L10,5 L0,10 z" fill={LINEA} />
          </marker>
        </defs>
        {d.aristas.map((a, i) => {
          const camino = recorrido(a, d.nodos)
          const [x, y] = a.pos_etiqueta ?? [camino[0][0] + 8, camino[0][1] - 6]
          return (
            <React.Fragment key={i}>
              {linea(camino, 'l', !a.sin_flecha)}
              {a.etiqueta && (
                <text x={x} y={y} fontSize={14} fontWeight={600} fill="var(--texto)">
                  {a.etiqueta}
                </text>
              )}
            </React.Fragment>
          )
        })}
        {d.lineas?.map((l, i) => linea(l, `l${i}`, true))}
        {d.trazos?.map((l, i) => linea(l, `t${i}`, false))}
        {d.uniones?.map(([x, y], i) => <circle key={`u${i}`} cx={x} cy={y} r={3.5} fill={LINEA} />)}
        {Object.entries(d.nodos).map(([clave, n]) => {
          const [fill, stroke, color] = ESTILO[n.forma]
          const [w, h] = tamano(n)
          const { x, y, forma } = n
          const caja = { fill, stroke, strokeWidth: 2 }
          const terminal = forma === 'inicio' || forma === 'fin'
          const lineas = n.texto.split('\n')
          const y0 = y - (lineas.length - 1) * 10 + 5
          return (
            <React.Fragment key={clave}>
              {(terminal || forma === 'proceso' || forma === 'subproceso') && (
                <rect
                  x={x - w / 2}
                  y={y - h / 2}
                  width={w}
                  height={h}
                  rx={terminal ? h / 2 : 3}
                  {...caja}
                />
              )}
              {forma === 'subproceso' &&
                [12, w - 12].map((dx) => (
                  <line
                    key={dx}
                    x1={x - w / 2 + dx}
                    y1={y - h / 2}
                    x2={x - w / 2 + dx}
                    y2={y + h / 2}
                    stroke={stroke}
                    strokeWidth={2}
                  />
                ))}
              {forma === 'conector' && <circle cx={x} cy={y} r={w / 2} {...caja} />}
              {forma === 'decision' && (
                <polygon
                  points={puntos([
                    [x, y - h / 2],
                    [x + w / 2, y],
                    [x, y + h / 2],
                    [x - w / 2, y],
                  ])}
                  {...caja}
                />
              )}
              {(forma === 'entrada' || forma === 'salida') && (
                <polygon
                  points={puntos([
                    [x - w / 2 + 16, y - h / 2],
                    [x + w / 2 + 16, y - h / 2],
                    [x + w / 2 - 16, y + h / 2],
                    [x - w / 2 - 16, y + h / 2],
                  ])}
                  {...caja}
                />
              )}
              {lineas.map((t, k) => (
                <text
                  key={k}
                  x={x}
                  y={y0 + 20 * k}
                  fontSize={15}
                  textAnchor="middle"
                  fill={color}
                  fontWeight={terminal ? 700 : undefined}
                >
                  {t}
                </text>
              ))}
            </React.Fragment>
          )
        })}
        {d.textos?.map((t, i) => (
          <text
            key={`x${i}`}
            x={t.x}
            y={t.y}
            fontSize={t.tam ?? 14}
            textAnchor={t.ancla ?? 'start'}
            fontWeight={t.peso ?? 400}
            fill={`var(${t.color ?? '--texto'})`}
          >
            {t.texto}
          </text>
        ))}
      </svg>
    </div>
  )
}

export default DiagramaFlujo
