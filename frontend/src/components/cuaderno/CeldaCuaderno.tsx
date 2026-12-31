import React, { useState } from 'react'
import remarkMath from 'remark-math'
import rehypeKatex from 'rehype-katex'
import { ArrowDown, ArrowUp, Loader2, Play, RotateCcw, Trash2 } from 'lucide-react'
import Markdown from '../Markdown'
import type { Celda, Resultado } from './cuaderno'
import EditorCelda from './EditorCelda'
import SalidaCelda from './SalidaCelda'

const REMARK = [remarkMath]
// MathML: lo dibuja el navegador y lo leen los lectores de pantalla, sin bajar
// la hoja de estilos ni las fuentes de KaTeX.
const REHYPE: React.ComponentProps<typeof Markdown>['rehype'] = [
  [rehypeKatex, { output: 'mathml' }],
]

const Texto = ({ children }: { children: string }) => (
  <Markdown
    className="prose prose-slate max-w-none min-w-0 [&_math[display=block]]:overflow-x-auto [&_math[display=block]]:py-1"
    remark={REMARK}
    rehype={REHYPE}
  >
    {children}
  </Markdown>
)

const BOTON =
  'inline-flex items-center gap-1 rounded border border-borde-control px-2 py-1 text-xs text-texto hover:bg-superficie disabled:cursor-not-allowed disabled:opacity-50'

interface Props {
  celda: Celda
  /** Posicion entre las celdas de su tipo, para nombrarla. */
  numero: number
  resultado?: Resultado
  ocupado: boolean
  modificada: boolean
  esPrimera: boolean
  esUltima: boolean
  onCambio: (fuente: string) => void
  onEjecutar: () => void
  onRestablecer: () => void
  onMover: (salto: -1 | 1) => void
  onBorrar: () => void
}

const CeldaCuaderno: React.FC<Props> = (p) => {
  const { celda, resultado } = p
  const [editando, setEditando] = useState(celda.modo === 'propia')
  const propia = celda.modo === 'propia'
  const nombre = `${celda.tipo === 'codigo' ? 'Código' : 'Texto'} ${p.numero}`

  if (celda.tipo === 'texto' && !propia) {
    return (
      <div className="px-1 py-2">
        <Texto>{celda.fuente}</Texto>
      </div>
    )
  }

  const corriendo = resultado?.estado === 'corriendo'
  const enOrden = resultado?.numero ? `[${resultado.numero}]` : '[ ]'

  return (
    <section
      aria-label={nombre}
      className={`card min-w-0 overflow-hidden ${celda.modo === 'completar' ? 'border-acento' : ''}`}
      // Aqui y no con un atajo de Monaco: los suyos son globales, y con varios
      // editores en la pagina siempre responde el ultimo.
      onKeyDownCapture={(e) => {
        if (e.key !== 'Enter' || !e.shiftKey) return
        e.preventDefault()
        e.stopPropagation()
        if (celda.tipo === 'texto') setEditando(false)
        else if (!p.ocupado) p.onEjecutar()
      }}
    >
      <div className="flex flex-wrap items-center gap-2 bg-superficie-2 px-3 py-2">
        {celda.tipo === 'codigo' && (
          <button
            onClick={p.onEjecutar}
            disabled={p.ocupado}
            aria-label={`Ejecutar ${nombre}`}
            className={BOTON}
          >
            {corriendo ? <Loader2 className="h-3 w-3 animate-spin" /> : <Play className="h-3 w-3" />}
            Ejecutar
          </button>
        )}
        <span className="text-xs text-texto-suave">
          {celda.tipo === 'codigo' && <span className="mr-2 font-mono">{enOrden}</span>}
          {celda.modo === 'completar' ? 'Para completar' : propia ? 'Tu celda' : ''}
        </span>
        <div className="ml-auto flex flex-wrap gap-2">
          {celda.modo === 'completar' && p.modificada && (
            <button onClick={p.onRestablecer} disabled={p.ocupado} className={BOTON}>
              <RotateCcw className="h-3 w-3" />
              Código inicial
            </button>
          )}
          {propia && (
            <>
              {celda.tipo === 'texto' && (
                <button onClick={() => setEditando(!editando)} className={BOTON}>
                  {editando ? 'Ver' : 'Editar'}
                </button>
              )}
              <button
                onClick={() => p.onMover(-1)}
                disabled={p.ocupado || p.esPrimera}
                aria-label={`Subir ${nombre}`}
                className={BOTON}
              >
                <ArrowUp className="h-3 w-3" />
              </button>
              <button
                onClick={() => p.onMover(1)}
                disabled={p.ocupado || p.esUltima}
                aria-label={`Bajar ${nombre}`}
                className={BOTON}
              >
                <ArrowDown className="h-3 w-3" />
              </button>
              <button
                onClick={p.onBorrar}
                disabled={p.ocupado}
                aria-label={`Borrar ${nombre}`}
                className={BOTON}
              >
                <Trash2 className="h-3 w-3" />
              </button>
            </>
          )}
        </div>
      </div>

      {celda.tipo === 'texto' ? (
        editando ? (
          <textarea
            value={celda.fuente}
            onChange={(e) => p.onCambio(e.target.value)}
            aria-label={`Editar ${nombre}`}
            placeholder="Escribe aquí. Puedes usar Markdown y fórmulas entre $."
            className="block min-h-[7rem] w-full border-borde-control bg-superficie p-4 text-sm text-texto focus:outline-none focus:ring-2 focus:ring-inset focus:ring-acento"
          />
        ) : (
          <div className="p-4">
            <Texto>{celda.fuente || '*Celda vacía*'}</Texto>
          </div>
        )
      ) : celda.modo === 'fija' ? (
        <div className="[&_.not-prose]:my-0 [&_pre]:rounded-none">
          <Texto>{`~~~~~python\n${celda.fuente}\n~~~~~`}</Texto>
        </div>
      ) : (
        <EditorCelda valor={celda.fuente} etiqueta={`Editar ${nombre}`} onCambio={p.onCambio} />
      )}

      {resultado && <SalidaCelda resultado={resultado} />}
    </section>
  )
}

export default CeldaCuaderno
