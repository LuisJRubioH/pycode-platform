import { Link } from 'react-router-dom'
import { rutaEntrada, type Tema, type TemaIndice } from './tipos'

interface Props {
  indice: TemaIndice[]
  /** Temas ya cargados: de ellos sale la firma. */
  temas: Record<string, Tema>
  consulta: string
  onCambio: (consulta: string) => void
  onElegir: () => void
}

// Sin tildes ni mayusculas: "indice" encuentra "Índices".
const plano = (texto: string) =>
  texto
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()

/** Filtra por titulo y firma, todo en el navegador. */
export default function BuscadorReferencia({
  indice,
  temas,
  consulta,
  onCambio,
  onElegir,
}: Props) {
  const buscado = plano(consulta.trim())
  const resultados = !buscado
    ? []
    : indice.flatMap((t) => {
        const firmas = new Map(temas[t.tema]?.entradas.map((e) => [e.slug, e.firma]))
        return t.grupos
          .flatMap((g) => g.entradas)
          .filter((e) => plano(`${e.titulo} ${firmas.get(e.slug) ?? ''}`).includes(buscado))
          .map((e) => ({ ...e, tema: t.tema, temaTitulo: t.titulo }))
      })

  return (
    <div className="mb-3">
      <label htmlFor="buscar-referencia" className="mb-1 block text-xs font-semibold text-texto-suave">
        Buscar en la documentación
      </label>
      <input
        id="buscar-referencia"
        type="search"
        value={consulta}
        onChange={(e) => onCambio(e.target.value)}
        placeholder="setdefault, split, sort…"
        className="w-full rounded-lg border border-borde-control bg-superficie px-3 py-2 text-sm"
      />
      {buscado && (
        <>
          <p role="status" className="mt-2 text-xs text-texto-suave">
            {resultados.length === 0
              ? 'Sin resultados.'
              : `${resultados.length} resultado${resultados.length === 1 ? '' : 's'}`}
          </p>
          <ul aria-label="Resultados" className="mt-1 max-h-96 overflow-y-auto text-sm">
            {resultados.map((r) => (
              <li key={`${r.tema}/${r.slug}`}>
                <Link
                  to={rutaEntrada(r.tema, r.slug)}
                  onClick={onElegir}
                  className="block rounded px-2 py-1.5 text-texto hover:bg-superficie-2"
                >
                  <span className="break-words">{r.titulo}</span>
                  <span className="block text-xs text-texto-suave">{r.temaTitulo}</span>
                </Link>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  )
}
