import React from 'react'
import { CONTENEDOR, SECCION, TITULO } from './estilos'

const FILAS = [
  {
    titulo: 'Teoría',
    texto: 'La idea completa: qué es, cómo se escribe y por qué funciona.',
    nota: 'Escrita para quien empieza, sin saltarse pasos.',
  },
  {
    titulo: 'Ejemplos',
    texto: 'Código con su salida, que puedes copiar al editor y cambiar.',
    nota: 'El editor ejecuta Python en tu navegador con Pyodide.',
  },
  {
    titulo: 'Ejercicios',
    texto: 'Al final de la lección, con pruebas automáticas que revisan tu código.',
    nota: 'Si te trabas, le puedes preguntar al tutor de IA.',
  },
  {
    titulo: 'Al final del módulo',
    texto: 'Un proyecto que junta lo visto y un certificado con código de verificación.',
    nota: 'Además: retos de programación y puzzles con puntaje ELO.',
  },
]

const Leccion: React.FC = () => (
  <section id="leccion" className={`${CONTENEDOR} ${SECCION} scroll-mt-[72px]`}>
    <h2 className={`${TITULO} mb-7`}>Así se ve una lección por dentro</h2>
    <div className="border-b border-linea">
      {FILAS.map((f) => (
        <div
          key={f.titulo}
          className="grid gap-3 border-t border-linea py-4 min-[861px]:grid-cols-[1.4fr_1fr] min-[861px]:gap-10"
        >
          <div>
            <h3 className="mb-1 text-xl font-extrabold">{f.titulo}</h3>
            <p>{f.texto}</p>
          </div>
          <p className="text-[15px] text-texto-suave min-[861px]:border-l-[3px] min-[861px]:border-acento min-[861px]:pl-4 min-[861px]:text-base">
            {f.nota}
          </p>
        </div>
      ))}
    </div>
  </section>
)

export default Leccion
