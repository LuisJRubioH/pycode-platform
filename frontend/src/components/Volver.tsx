import React from 'react'
import { Link, useLocation, useSearchParams } from 'react-router-dom'
import { ArrowLeft } from 'lucide-react'
import { leerDesde } from '../services/volver'

const Volver: React.FC = () => {
  const [params] = useSearchParams()
  const { pathname } = useLocation()
  const origen = leerDesde(params)
  // El editor con ejercicio, ejemplo o reto ya trae su propio "Volver".
  const conBarraPropia =
    pathname === '/editor' && ['lesson', 'leccion', 'ref', 'challenge'].some((p) => params.has(p))
  if (!origen || conBarraPropia) return null
  return (
    <Link to={origen.ruta} className="btn-secondary mb-4 inline-flex">
      <ArrowLeft className="h-4 w-4 mr-2" aria-hidden="true" />
      {origen.texto}
    </Link>
  )
}

export default Volver
