import React, { useMemo } from 'react'
import DOMPurify from 'dompurify'
import type { Resultado } from './cuaderno'

// Solo lo que trae una tabla de pandas: nada de estilos, imagenes ni enlaces.
const TABLA = {
  ALLOWED_TAGS: ['table', 'thead', 'tbody', 'tr', 'th', 'td', 'p', 'div'],
  ALLOWED_ATTR: ['colspan', 'rowspan'],
}

const SalidaCelda: React.FC<{ resultado: Resultado }> = ({ resultado }) => {
  const { texto, valor, valorHtml, imagenes = [], error, estado } = resultado
  const tabla = useMemo(() => valorHtml && DOMPurify.sanitize(valorHtml, TABLA), [valorHtml])
  if (estado === 'corriendo') return null
  if (!texto && !valor && !tabla && !error && imagenes.length === 0) return null

  return (
    <div className="space-y-3 border-t border-linea p-4 text-sm text-texto">
      {texto && <pre className="overflow-x-auto whitespace-pre font-mono">{texto}</pre>}
      {imagenes.map((png, i) => (
        <img
          key={i}
          src={`data:image/png;base64,${png}`}
          alt={`Gráfica ${i + 1} de la celda`}
          className="h-auto max-w-full rounded bg-white"
        />
      ))}
      {tabla ? (
        <div
          className="overflow-x-auto [&_td]:border [&_td]:border-linea [&_td]:px-2 [&_td]:py-1 [&_th]:border [&_th]:border-linea [&_th]:px-2 [&_th]:py-1 [&_th]:text-left"
          dangerouslySetInnerHTML={{ __html: tabla }}
        />
      ) : (
        valor && <pre className="overflow-x-auto whitespace-pre font-mono">{valor}</pre>
      )}
      {error && (
        <pre className="overflow-x-auto whitespace-pre-wrap rounded bg-error-fondo p-3 font-mono text-error">
          {error}
        </pre>
      )}
    </div>
  )
}

export default SalidaCelda
