import React from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { Menu, X, LogOut } from 'lucide-react'
import { useAuthStore } from '../stores/authStore'
import BotonTema from './BotonTema'
import Logo from './Logo'

const ENLACES = [
  { to: '/lessons', texto: 'Rutas' },
  { to: '/referencia', texto: 'Documentación' },
  { to: '/competencias', texto: 'Competencias' },
  { to: '/editor', texto: 'Editor' },
  { to: '/challenges', texto: 'Retos' },
  { to: '/puzzles', texto: 'Puzzles' },
  { to: '/interview', texto: 'Entrevista' },
  { to: '/tutor', texto: 'Tutor IA' },
]

const claseEnlace = ({ isActive }: { isActive: boolean }) =>
  isActive
    ? 'text-texto font-bold underline decoration-principal decoration-2 underline-offset-8'
    : 'text-texto-suave hover:text-texto'

const Navbar: React.FC = () => {
  const [isOpen, setIsOpen] = React.useState(false)
  const { isAuthenticated, user, logout } = useAuthStore()
  const navigate = useNavigate()
  const cerrar = () => setIsOpen(false)

  const handleLogout = () => {
    logout()
    navigate('/')
    cerrar()
  }

  return (
    <nav className="bg-superficie border-b border-linea">
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center gap-3 h-16">
          <Link to="/" className="flex shrink-0 items-center">
            <Logo className="h-14 lg:h-12 xl:h-14" />
          </Link>

          <div className="hidden lg:flex items-center gap-2.5 whitespace-nowrap text-sm xl:gap-6 xl:text-base">
            {ENLACES.map(({ to, texto }) => (
              <NavLink key={to} to={to} className={claseEnlace}>
                {texto}
              </NavLink>
            ))}
            {isAuthenticated ? (
              <>
                <NavLink to="/dashboard" className={claseEnlace}>
                  Dashboard
                </NavLink>
                <span className="hidden xl:inline text-sm text-texto-suave">{user?.username}</span>
                <button
                  onClick={handleLogout}
                  className="flex items-center gap-1 text-texto-suave hover:text-error"
                >
                  <LogOut className="h-4 w-4" aria-hidden="true" />
                  Salir
                </button>
              </>
            ) : (
              <>
                <NavLink to="/login" className={claseEnlace}>
                  Iniciar Sesión
                </NavLink>
                <Link to="/register" className="btn-primary">
                  Registrarse
                </Link>
              </>
            )}
          </div>

          <div className="flex items-center gap-2">
            <BotonTema />
            <button
              type="button"
              onClick={() => setIsOpen(!isOpen)}
              aria-label={isOpen ? 'Cerrar menú' : 'Abrir menú'}
              aria-expanded={isOpen}
              className="lg:hidden inline-flex h-11 w-11 items-center justify-center rounded-md border border-borde-control text-texto"
            >
              {isOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
            </button>
          </div>
        </div>

        {isOpen && (
          <div className="lg:hidden py-4 border-t border-linea">
            <div className="flex flex-col items-start space-y-4">
              {ENLACES.map(({ to, texto }) => (
                <NavLink key={to} to={to} className={claseEnlace} onClick={cerrar}>
                  {texto}
                </NavLink>
              ))}
              {isAuthenticated ? (
                <>
                  <NavLink to="/dashboard" className={claseEnlace} onClick={cerrar}>
                    Dashboard
                  </NavLink>
                  <button
                    onClick={handleLogout}
                    className="flex items-center gap-1 text-texto-suave hover:text-error"
                  >
                    <LogOut className="h-4 w-4" aria-hidden="true" />
                    Cerrar Sesión
                  </button>
                </>
              ) : (
                <>
                  <NavLink to="/login" className={claseEnlace} onClick={cerrar}>
                    Iniciar Sesión
                  </NavLink>
                  <Link to="/register" className="btn-primary" onClick={cerrar}>
                    Registrarse
                  </Link>
                </>
              )}
            </div>
          </div>
        )}
      </div>
    </nav>
  )
}

export default Navbar
