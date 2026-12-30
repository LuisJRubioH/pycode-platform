import React from 'react'
import { Link } from 'react-router-dom'
import { BOTON, CONTENEDOR, SECCION, TITULO } from './estilos'

export const Cierre: React.FC<{ conSesion: boolean }> = ({ conSesion }) => (
  <section
    className={`${CONTENEDOR} ${SECCION} grid items-end gap-7 min-[861px]:grid-cols-[1.3fr_1fr] min-[861px]:gap-8`}
  >
    <div>
      <h2 className={`${TITULO} mb-2.5`}>Empieza hoy por la primera lección.</h2>
      <p className="max-w-[560px] text-lg text-texto-suave">
        Crea tu cuenta y elige la ruta. Tu avance se guarda lección por lección.
      </p>
    </div>
    <div className="flex flex-col items-start gap-3">
      <Link to={conSesion ? '/dashboard' : '/register'} className={BOTON}>
        {conSesion ? 'Ir a mi panel' : 'Crear cuenta'}
      </Link>
      {!conSesion && (
        <p className="text-base text-texto-suave">
          ¿Ya tienes cuenta?{' '}
          <Link to="/login" className="font-bold text-enlace hover:underline">
            Entrar
          </Link>
        </p>
      )}
    </div>
  </section>
)

export const Pie: React.FC<{ conSesion: boolean }> = ({ conSesion }) => (
  <footer className="bg-tablero text-[15px] text-texto-tablero">
    <div className={`${CONTENEDOR} flex flex-wrap items-center justify-between gap-x-8 gap-y-3.5 py-6`}>
      <img src="/brand/pycode_logo_oscuro.svg" alt="PyCode" width={144} height={48} className="h-12 aspect-[3/1] object-cover" />
      <nav aria-label="Pie de página" className="flex flex-wrap gap-x-6 gap-y-2.5">
        <Link to={conSesion ? '/elige-ruta' : '/register'} className="underline">
          Rutas
        </Link>
        <Link to="/referencia" className="underline">
          Documentación de Python
        </Link>
        <Link to="/editor" className="underline">
          Editor
        </Link>
        <Link to="/puzzles" className="underline">
          Puzzles
        </Link>
      </nav>
    </div>
  </footer>
)
