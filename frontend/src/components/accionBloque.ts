import { createContext, type ReactNode } from 'react'

/** Lo que una pagina cuelga bajo el bloque de codigo que abre en `linea`. */
export const AccionBloque = createContext<
  ((linea: number) => { id: string; contenido: ReactNode } | null) | null
>(null)
