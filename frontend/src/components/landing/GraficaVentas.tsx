import React from 'react'

const BARRAS = [
  { mes: 'ene', x: 45, y: 30, alto: 90 },
  { mes: 'feb', x: 95, y: 18.75, alto: 101.25 },
  { mes: 'mar', x: 145, y: 46.5, alto: 73.5 },
  { mes: 'abr', x: 195, y: 12, alto: 108, destacada: true },
]

const GraficaVentas: React.FC = () => (
  <svg
    viewBox="0 -6 260 156"
    className="w-full max-w-[320px]"
    role="img"
    aria-label="Gráfica de barras: ene 120, feb 135, mar 98, abr 160 unidades; abril, el mes más alto, resaltado"
  >
    <line x1="30" y1="120" x2="250" y2="120" stroke="var(--borde-control)" strokeWidth="1.5" />
    {BARRAS.map((b) => (
      <g key={b.mes}>
        <rect
          x={b.x}
          y={b.y}
          width="34"
          height={b.alto}
          fill={b.destacada ? 'var(--grafica-1)' : 'var(--grafica-contexto)'}
        />
        <text x={b.x + 17} y="138" textAnchor="middle" fontSize="12" fill="var(--grafica-texto)">
          {b.mes}
        </text>
      </g>
    ))}
    <text x="212" y="8" textAnchor="middle" fontSize="12" fontWeight="700" fill="var(--texto)">
      160
    </text>
  </svg>
)

export default GraficaVentas
