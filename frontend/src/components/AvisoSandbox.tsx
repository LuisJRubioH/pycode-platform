import { useEffect, useState } from 'react'
import { useAvisoSandbox } from '@/sandbox/avisos'

/** Pasado este tiempo se sugiere mirar la conexion. No se corta solo: una red
 * lenta pero viva acaba bajando las librerias. */
const TARDA_MUCHO_S = 60

/** Que se esta descargando y desde hace cuanto, mientras el codigo no arranca. */
export default function AvisoSandbox({ consejo }: { consejo?: string }) {
  const aviso = useAvisoSandbox()
  const [ahora, setAhora] = useState(0)
  useEffect(() => {
    if (!aviso) return
    setAhora(Date.now())
    const reloj = setInterval(() => setAhora(Date.now()), 1000)
    return () => clearInterval(reloj)
  }, [aviso])

  if (!aviso) return null
  const segundos = Math.max(0, Math.floor((ahora - aviso.desde) / 1000))
  return (
    <div className="text-sm text-texto-suave">
      <p role="status">
        <span className="font-medium text-texto">{aviso.texto}...</span>{' '}
        La primera vez puede tardar cerca de un minuto; después es mucho más rápido.
      </p>
      {/* Fuera del `status`: un lector de pantalla leeria cada segundo. */}
      <p aria-hidden="true">{segundos} s</p>
      {segundos >= TARDA_MUCHO_S && (
        <p role="status" className="mt-1 text-aviso">
          Está tardando más de lo normal. Revisa tu conexión{consejo ? ` ${consejo}` : ''}.
        </p>
      )}
    </div>
  )
}
