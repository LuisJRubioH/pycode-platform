import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useSinMovimiento } from './useSinMovimiento'
import { BOTON, CONTENEDOR, SECCION } from './estilos'

const FRASES = ['Aprende Python escribiendo Python.', 'A programar se aprende programando.']

const Hero: React.FC<{ conSesion: boolean; pausado: boolean }> = ({ conSesion, pausado }) => {
  const sinMovimiento = useSinMovimiento()
  const [indice, setIndice] = useState(0)
  const [visible, setVisible] = useState(true)
  const quieto = pausado || sinMovimiento

  useEffect(() => {
    if (quieto) {
      setVisible(true)
      return
    }
    let fundido: ReturnType<typeof setTimeout>
    const ciclo = setInterval(() => {
      setVisible(false)
      fundido = setTimeout(() => {
        setIndice((i) => (i + 1) % FRASES.length)
        setVisible(true)
      }, 300)
    }, 6000)
    return () => {
      clearInterval(ciclo)
      clearTimeout(fundido)
    }
  }, [quieto])

  return (
    <section id="inicio" className={`${CONTENEDOR} ${SECCION}`}>
      <div className="grid gap-7 min-[861px]:grid-cols-2 min-[861px]:gap-14">
        <div className="flex min-w-0 flex-col gap-5">
          <h1 className="min-h-[3.3em] text-[38px] font-extrabold leading-[1.08] tracking-tight min-[861px]:min-h-[2.2em] min-[861px]:text-[54px]">
            <span className="sr-only">{FRASES[0]}</span>
            <span
              aria-hidden="true"
              className={`block transition-opacity duration-300 ${visible ? 'opacity-100' : 'opacity-0'}`}
            >
              {FRASES[indice]}
            </span>
          </h1>
          <p className="max-w-[520px] text-lg text-texto-suave">
            Lecciones con la teoría completa y ejemplos de código. Escribes y ejecutas tu código en
            el editor de la plataforma, sin instalar nada. Si le escribes al tutor de IA, te
            responde con preguntas y pistas, no con la solución.
          </p>
          <p className="hidden max-w-[520px] text-lg text-texto-suave min-[861px]:block">
            Empiezas desde cero y sigues hasta análisis de datos, Machine Learning e inteligencia
            artificial, a tu ritmo.
          </p>
          <div className="mt-1 flex flex-wrap items-center gap-x-6 gap-y-3">
            <Link to={conSesion ? '/dashboard' : '/register'} className={BOTON}>
              {conSesion ? 'Ir a mi panel' : 'Crear cuenta'}
            </Link>
            <a href="#reto" className="font-bold text-enlace hover:underline">
              Primero quiero probar un puzzle
            </a>
          </div>
        </div>

        <figure className="min-w-0 rounded-[10px] bg-tablero p-6 text-texto-tablero">
          <figcaption className="mb-3 text-[15px] text-texto-tablero-suave">
            De la lección «Listas, Tuplas y Diccionarios», ruta Python
          </figcaption>
          <p className="mb-3.5">
            Una lista guarda cosas en orden y se puede modificar después de creada.
          </p>
          <pre
            tabIndex={0}
            className="overflow-x-auto rounded-md bg-black/25 px-4 py-3.5 font-mono text-[15px] leading-7"
          >
            {`notas = [7, 9, 4]\nnotas.append(10)\nnotas[0] = 8\nprint(notas)`}
          </pre>
          <p className="mt-2.5 font-mono text-[15px] text-texto-tablero-suave">
            Salida: <span className="text-texto-tablero">[8, 9, 4, 10]</span>
          </p>
          <p className="mt-4 border-t border-dashed border-white/30 pt-3.5 text-base">
            La lección cierra con ejercicios como «Frecuencia de palabras», que se corrigen con
            pruebas automáticas.
          </p>
        </figure>
      </div>
    </section>
  )
}

export default Hero
