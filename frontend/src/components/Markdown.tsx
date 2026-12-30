import React from 'react'
import type { Element } from 'hast'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import resaltarCodigo from './resaltado'
// Tema del resaltado. Se empaqueta con el bundle: no sale ninguna peticion
// a un CDN, asi que no hay que tocar la CSP.
import 'highlight.js/styles/github-dark.css'
import MarkdownCodeBlock from './MarkdownCodeBlock'

// Solo imagenes propias, servidas desde public/lecciones/: el contenido no
// hace que el navegador del alumno pida nada a otro sitio. `..` saldria de la
// carpeta, asi que tampoco vale. Fondo blanco porque las graficas lo suponen.
function Imagen({ src, alt = '' }: React.ImgHTMLAttributes<HTMLImageElement>) {
  if (!src?.startsWith('/lecciones/') || src.includes('..')) return <span>{alt}</span>
  return (
    <figure>
      <img
        src={src}
        alt={alt}
        loading="lazy"
        decoding="async"
        className="my-0 h-auto max-w-full rounded-lg border border-linea bg-superficie"
      />
    </figure>
  )
}

// Markdown mete cada imagen en un parrafo y <figure> no puede ir dentro de
// <p>: ese parrafo pasa a ser un <div>.
function Parrafo({
  node,
  ...props
}: React.HTMLAttributes<HTMLParagraphElement> & { node?: Element }) {
  const conImagen = node?.children.some((h) => h.type === 'element' && h.tagName === 'img')
  return conImagen ? <div {...props} /> : <p {...props} />
}

// Las tablas de markdown no traen scroll propio: al estrechar la columna
// pueden desbordar la tarjeta y hacer que scrollee la pagina entera. Se
// envuelven para que scrollee solo la tabla.
const COMPONENTES = {
  img: Imagen,
  p: Parrafo,
  pre: MarkdownCodeBlock,
  table: ({ children, ...props }: React.HTMLAttributes<HTMLTableElement>) => (
    <div className="overflow-x-auto">
      <table {...props}>{children}</table>
    </div>
  ),
}

interface MarkdownProps {
  children: string
  /** Clases del contenedor. Por defecto, la tipografia de las lecciones. */
  className?: string
}

/**
 * Markdown con la misma configuracion en toda la plataforma: GFM (tablas,
 * listas de tareas), resaltado de codigo y boton de copiar en los bloques.
 * react-markdown no interpreta HTML crudo, asi que el contenido no puede
 * inyectar etiquetas.
 */
// El plugin de tipografia pinta el codigo inline entre backticks con
// `code::before/::after`: el alumno veia `nombre` con las comillas de Markdown
// aunque el texto ya estuviera renderizado. Se quitan y se usa un fondo suave.
// Los bloques de codigo van en `not-prose` (MarkdownCodeBlock) y no les afecta.
// `break-words`: una llamada larga sin espacios (`RandomForestClassifier(...`)
// ensanchaba la pagina en el celular.
const CODIGO_INLINE =
  'prose-code:before:content-none prose-code:after:content-none prose-code:rounded prose-code:bg-superficie-2 prose-code:px-1 prose-code:py-0.5 prose-code:font-medium prose-code:break-words'

const Markdown: React.FC<MarkdownProps> = ({ children, className = 'prose prose-slate' }) => (
  <div className={`${className} ${CODIGO_INLINE}`}>
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      rehypePlugins={[resaltarCodigo]}
      components={COMPONENTES}
    >
      {children}
    </ReactMarkdown>
  </div>
)

export default Markdown
