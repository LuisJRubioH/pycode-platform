import React, { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { getRutaActiva, RutaContext } from '../services/rutas'
import { useAuthStore } from '../stores/authStore'

/**
 * Envuelve /dashboard y /lessons: quien ha iniciado sesion y aun no ha elegido
 * ruta va a /elige-ruta. Solo redirige si la API responde `route: null`; ante
 * un error o una respuesta rara se muestra la pagina como siempre. Sin sesion
 * no se consulta nada.
 */
const RequiereRuta: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const conSesion = useAuthStore((state) => !!state.accessToken)
  const [estado, setEstado] = useState<{ route: string | null | undefined } | null>(null)

  useEffect(() => {
    if (!conSesion) return
    let vigente = true
    getRutaActiva().then((route) => {
      if (vigente) setEstado({ route })
    })
    return () => {
      vigente = false
    }
  }, [conSesion])

  if (!conSesion) return <>{children}</>

  if (!estado) {
    return (
      <div role="status" className="card p-6 text-sm text-texto-suave">
        Cargando...
      </div>
    )
  }

  if (estado.route === null) return <Navigate to="/elige-ruta" replace />

  return <RutaContext.Provider value={estado.route ?? null}>{children}</RutaContext.Provider>
}

export default RequiereRuta
