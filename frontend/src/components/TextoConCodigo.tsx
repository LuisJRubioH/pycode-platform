/** Texto corto de una línea: lo que va entre `comillas invertidas` se ve como código. */
export default function TextoConCodigo({ children }: { children: string }) {
  // Con un grupo en la expresión, split deja el código en las posiciones impares.
  return (
    <>
      {children.split(/`([^`\n]+)`/).map((parte, i) =>
        i % 2 ? (
          <code key={i} className="break-words rounded bg-superficie-2 px-1 py-0.5 font-mono text-texto">
            {parte}
          </code>
        ) : (
          parte
        )
      )}
    </>
  )
}
