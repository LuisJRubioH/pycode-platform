import React, { useState } from 'react'
import { CONTENEDOR, SECCION, TITULO } from './estilos'

const OPCIONES = ['[0, 1, 2, 3] 4', '[1, 2, 3] 3', '[1, 2, 3] 4', 'Da error']
const CORRECTA = 2

const PuzzleMuestra: React.FC = () => {
  const [elegida, setElegida] = useState<number | null>(null)
  const acierto = elegida === CORRECTA

  const estilo = (i: number) => {
    if (elegida !== null && i === CORRECTA) return 'border-exito bg-exito-fondo'
    if (elegida === i) return 'border-error bg-error-fondo'
    return 'border-borde-control bg-fondo hover:border-principal'
  }

  return (
    <section id="reto" className="scroll-mt-[72px] border-y border-linea bg-superficie">
      <div className={`${CONTENEDOR} ${SECCION} grid gap-7 min-[861px]:grid-cols-2 min-[861px]:gap-12`}>
        <div className="min-w-0">
          <h2 className={`${TITULO} mb-2.5`}>¿Qué imprime este código?</h2>
          <p className="mb-5 text-lg text-texto-suave">
            Un puzzle de muestra. En la sección Puzzles escribes tú la salida y tu puntaje ELO
            cambia según aciertes.
          </p>
          <pre
            tabIndex={0}
            className="overflow-x-auto rounded-[10px] bg-tablero px-5 py-5 font-mono text-base leading-7 text-texto-tablero"
          >
            {`nums = [3, 1, 2]\norden = sorted(nums)\nnums.append(0)\nprint(orden, len(nums))`}
          </pre>
        </div>
        <fieldset className="flex min-w-0 flex-col gap-2.5">
          <legend className="mb-3 font-bold">Elige una respuesta</legend>
          {OPCIONES.map((opcion, i) => (
            <button
              key={opcion}
              type="button"
              onClick={() => setElegida(i)}
              aria-pressed={elegida === i}
              className={`flex min-h-[52px] items-center gap-3.5 rounded-md border-2 px-4 py-3 text-left font-mono ${estilo(i)}`}
            >
              <span className="font-sans font-extrabold text-texto-suave">{'ABCD'[i]}</span>
              {opcion}
            </button>
          ))}
          <div role="status">
            {elegida !== null && (
              <div className={`mt-2 border-t-2 pt-3.5 ${acierto ? 'border-exito' : 'border-error'}`}>
                <p className="mb-1.5 font-extrabold">
                  {acierto ? 'Correcto: [1, 2, 3] 4' : 'No es esa. La salida es [1, 2, 3] 4'}
                </p>
                <p className="text-base text-texto-suave">
                  <code>sorted</code> crea una lista nueva, así que <code>orden</code> queda en{' '}
                  <code>[1, 2, 3]</code>. Luego <code>append</code> le agrega el 0 a{' '}
                  <code>nums</code>, que pasa a tener 4 elementos, y <code>orden</code> no cambia.
                </p>
              </div>
            )}
          </div>
        </fieldset>
      </div>
    </section>
  )
}

export default PuzzleMuestra
