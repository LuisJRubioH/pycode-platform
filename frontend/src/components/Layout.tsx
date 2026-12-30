import React from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import Navbar from './Navbar'

const Layout: React.FC = () => {
  // La portada trae su propio encabezado y ocupa todo el ancho.
  const portada = useLocation().pathname === '/'

  return (
    <div className="min-h-screen bg-fondo">
      {portada ? (
        <Outlet />
      ) : (
        <>
          <Navbar />
          <main className="container mx-auto px-4 py-4 sm:py-8">
            <Outlet />
          </main>
        </>
      )}
    </div>
  )
}

export default Layout
