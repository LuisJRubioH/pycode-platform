import React, { useState } from 'react'
import { Link } from 'react-router-dom'
import { Menu, X } from 'lucide-react'
import BotonTema from '../BotonTema'
import Logo from '../Logo'
import { CONTENEDOR } from './estilos'

const ANCLAS = [
  { href: '#rutas', texto: 'Rutas' },
  { href: '#leccion', texto: 'Cómo es una lección' },
  { href: '#reto', texto: 'Un puzzle' },
]

const Encabezado: React.FC<{ conSesion: boolean }> = ({ conSesion }) => {
  const [abierto, setAbierto] = useState(false)
  const cerrar = () => setAbierto(false)
  const boton =
    'inline-flex min-h-[44px] items-center justify-center rounded-md bg-principal px-4 font-bold text-sobre-principal hover:bg-principal-hover'

  const enlaces = (
    <>
      {ANCLAS.map((a) => (
        <a key={a.href} href={a.href} onClick={cerrar} className="text-texto hover:underline">
          {a.texto}
        </a>
      ))}
      {conSesion ? (
        <Link to="/dashboard" className={boton}>
          Ir a mi panel
        </Link>
      ) : (
        <>
          <Link to="/login" className="text-texto hover:underline">
            Entrar
          </Link>
          <Link to="/register" className={boton}>
            Crear cuenta
          </Link>
        </>
      )}
    </>
  )

  return (
    <header className="sticky top-0 z-10 border-b border-linea bg-fondo">
      <nav
        aria-label="Principal"
        className={`${CONTENEDOR} flex h-[72px] items-center justify-between gap-3`}
      >
        <a href="#inicio" className="flex shrink-0 items-center">
          <Logo className="h-16 min-[861px]:h-14 min-[1024px]:h-16" />
        </a>
        <div className="flex items-center gap-7">
          <div className="hidden items-center gap-5 whitespace-nowrap min-[861px]:flex min-[1024px]:gap-7">{enlaces}</div>
          <div className="flex items-center gap-2">
            <BotonTema />
            <button
              type="button"
              onClick={() => setAbierto(!abierto)}
              aria-label={abierto ? 'Cerrar menú' : 'Abrir menú'}
              aria-expanded={abierto}
              className="inline-flex h-11 w-11 items-center justify-center rounded-md border border-borde-control text-texto min-[861px]:hidden"
            >
              {abierto ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>
        </div>
      </nav>
      {abierto && (
        <div
          data-testid="menu-movil"
          className="flex flex-col gap-4 border-t border-linea px-5 pb-5 pt-4 min-[861px]:hidden"
        >
          {enlaces}
        </div>
      )}
    </header>
  )
}

export default Encabezado
