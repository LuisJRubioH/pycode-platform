import { useRef } from 'react'
import { Download, Maximize2, X } from 'lucide-react'

/**
 * Una grafica de la salida: ocupa todo el ancho del panel y se abre en grande.
 * El fondo se queda blanco tambien en modo oscuro: los colores los elige el
 * codigo del alumno y un trazo negro desapareceria sobre fondo oscuro.
 */
interface Props {
  png: string
  numero: number
  nombre?: string
}

export default function GraficaSalida({ png, numero, nombre = `Gráfica ${numero}` }: Props) {
  const dialogo = useRef<HTMLDialogElement>(null)
  const src = `data:image/png;base64,${png}`

  return (
    <div>
      <button
        type="button"
        onClick={() => dialogo.current?.showModal()}
        aria-label={`Ampliar la gráfica ${numero}`}
        className="group relative block w-full max-w-3xl cursor-zoom-in rounded bg-white"
      >
        <img src={src} alt={nombre} className="h-auto w-full rounded" />
        <span className="flex items-center justify-center gap-1.5 rounded-b border-t border-linea bg-superficie-2 px-2 py-1.5 text-xs text-texto group-hover:underline">
          <Maximize2 className="h-3.5 w-3.5" aria-hidden="true" />
          Ver en grande
        </span>
      </button>

      <dialog
        ref={dialogo}
        aria-label={nombre}
        // Escape cierra la grafica, no la pantalla completa del editor.
        onKeyDown={(e) => e.key === 'Escape' && e.stopPropagation()}
        onClick={(e) => e.target === e.currentTarget && dialogo.current?.close()}
        className="m-auto max-h-[96dvh] w-[min(96vw,75rem)] max-w-none overflow-hidden rounded-lg border border-linea bg-superficie p-0 text-texto backdrop:bg-black/70"
      >
        <div className="flex max-h-[96dvh] flex-col">
          <div className="flex items-center gap-2 border-b border-linea p-3">
            <p className="mr-auto font-medium">{nombre}</p>
            <a
              href={src}
              download={`grafica-${numero}.png`}
              className="btn-secondary inline-flex items-center gap-2 text-sm"
            >
              <Download className="h-4 w-4" aria-hidden="true" />
              Descargar
            </a>
            <button
              type="button"
              onClick={() => dialogo.current?.close()}
              aria-label="Cerrar la gráfica"
              className="btn-secondary p-2"
            >
              <X className="h-5 w-5" aria-hidden="true" />
            </button>
          </div>
          <div className="flex min-h-0 flex-1 bg-white p-2">
            <img src={src} alt="Vista ampliada" className="h-[calc(96dvh-6rem)] w-full object-contain" />
          </div>
        </div>
      </dialog>
    </div>
  )
}
