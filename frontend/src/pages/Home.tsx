import React, { useState } from 'react'
import Encabezado from '../components/landing/Encabezado'
import Hero from '../components/landing/Hero'
import Usos from '../components/landing/Usos'
import Rutas from '../components/landing/Rutas'
import Leccion from '../components/landing/Leccion'
import PuzzleMuestra from '../components/landing/PuzzleMuestra'
import { Cierre, Pie } from '../components/landing/Cierre'
import { useAuthStore } from '../stores/authStore'

const Home: React.FC = () => {
  const conSesion = useAuthStore((s) => s.isAuthenticated)
  // Pausar el bloque de codigo detiene tambien la frase del titulo.
  const [pausado, setPausado] = useState(false)

  return (
    <div className="text-[17px] leading-relaxed text-texto">
      <Encabezado conSesion={conSesion} />
      <main>
      <Hero conSesion={conSesion} pausado={pausado} />
      <Usos pausado={pausado} setPausado={setPausado} />
      <Rutas conSesion={conSesion} />
      <Leccion />
      <PuzzleMuestra />
      <Cierre conSesion={conSesion} />
      </main>
      <Pie conSesion={conSesion} />
    </div>
  )
}

export default Home
