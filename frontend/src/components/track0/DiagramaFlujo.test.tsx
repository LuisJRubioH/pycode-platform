import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/react'
import Markdown from '../Markdown'
import DiagramaFlujo from './DiagramaFlujo'
import PredictOutput from './PredictOutput'
import TraceTable from './TraceTable'
import { leerDiagrama, textoDeDiagrama } from './diagrama'

// Datos y SVG que genera `diagrama_flujo.py` (render_svg) con el contenido.
const DATOS = import.meta.glob<string>('./fixtures/*.json', { query: '?raw', import: 'default', eager: true })
const SVG = import.meta.glob<string>('./fixtures/*.svg', { query: '?raw', import: 'default', eager: true })

const DIBUJO = [
  'x', 'y', 'x1', 'y1', 'x2', 'y2', 'cx', 'cy', 'r', 'rx', 'width', 'height', 'points', 'd', 'viewBox',
  'fill', 'stroke', 'stroke-width', 'font-size', 'font-weight', 'text-anchor', 'marker-end', 'role',
]

/** Cada elemento con sus atributos de dibujo, sin ids ni formato de numeros. */
function resumen(svg: Element) {
  return [svg, ...svg.querySelectorAll('*')].map((e) => ({
    etiqueta: e.tagName,
    texto: e.children.length ? '' : e.textContent,
    atributos: DIBUJO.filter((a) => e.hasAttribute(a)).map((a) => {
      const valor = e
        .getAttribute(a)!
        .replace(/var\((--[\w-]+), #\w+\)/, 'var($1)')
        .replace(/url\(.*\)/, 'flecha')
      return `${a}=${valor.replace(/-?\d+(\.\d+)?/g, (n) => String(Math.round(Number(n) * 10) / 10))}`
    }),
  }))
}

const EUCLIDES = DATOS['./fixtures/euclides.json']
const dibujar = (json: string) =>
  render(<DiagramaFlujo diagrama={leerDiagrama(json)!} />).container.querySelector('svg')!

describe('DiagramaFlujo', () => {
  it('hay 6 diagramas de referencia', () => {
    expect(Object.keys(DATOS)).toHaveLength(6)
  })

  it.each(Object.keys(DATOS))('%s sale igual que el generador', (ruta) => {
    const referencia = new DOMParser().parseFromString(
      SVG[ruta.replace('.json', '.svg')],
      'image/svg+xml'
    ).documentElement
    expect(resumen(dibujar(DATOS[ruta]))).toEqual(resumen(referencia))
  })

  it('una flecha puede acabar en un punto suelto', () => {
    const d = JSON.parse(EUCLIDES)
    d.aristas.push({ de: d.aristas[0].de, a: '_', llega: [5, 7] })
    const lineas = dibujar(JSON.stringify(d)).querySelectorAll('polyline')
    expect(lineas[d.aristas.length - 1].getAttribute('points')).toMatch(/ 5,7$/)
    expect(textoDeDiagrama(d)).toBe(textoDeDiagrama(JSON.parse(EUCLIDES)))
  })

  it('repetido en la pagina, cada uno usa sus propios ids', () => {
    const a = dibujar(EUCLIDES)
    const b = dibujar(EUCLIDES)
    expect(a.querySelector('marker')!.id).not.toBe(b.querySelector('marker')!.id)
    expect(a).toHaveAccessibleName(leerDiagrama(EUCLIDES)!.titulo)
    expect(a).toHaveAccessibleDescription(leerDiagrama(EUCLIDES)!.descripcion)
  })

  it('el bloque de Markdown se dibuja, sin boton de copiar', () => {
    render(<Markdown>{'```diagrama\n' + EUCLIDES + '```'}</Markdown>)
    expect(screen.getByRole('img')).toBeInTheDocument()
    expect(screen.queryByRole('button')).not.toBeInTheDocument()
  })

  it.each(['{"id": ', '{}', '{"ancho":1,"alto":1,"titulo":"","descripcion":"","nodos":{},"aristas":[{"de":"a","a":"b"}]}'])(
    'con datos malos muestra el texto: %s',
    (json) => {
      render(<Markdown>{'Antes\n\n```diagrama\n' + json + '\n```\n\nDespués'}</Markdown>)
      expect(screen.queryByRole('img')).not.toBeInTheDocument()
      expect(screen.getByText(json.trim())).toBeInTheDocument()
      expect(screen.getByText('Después')).toBeInTheDocument()
    }
  )

  it('el tutor recibe la descripcion y las flechas', () => {
    const texto = textoDeDiagrama(leerDiagrama(EUCLIDES)!)
    expect(texto).toContain(leerDiagrama(EUCLIDES)!.descripcion)
    expect(texto).toMatch(/-> \[No\] /)
  })
})

describe('datos de las practicas', () => {
  it('predict_output: diagrama, registros y datos que se leen', () => {
    render(
      <PredictOutput
        spec={{
          diagrama: JSON.parse(EUCLIDES),
          valores: { est: [{ nombre: 'Ana', nota: 85 }], ok: true },
          entradas: [5, 7, -1],
        }}
        valor={{}}
        onChange={() => {}}
      />
    )
    expect(screen.getByRole('img')).toBeInTheDocument()
    expect(screen.getByText('est = [Registro(nombre: "Ana", nota: 85)]')).toBeInTheDocument()
    expect(screen.getByText('ok = Verdadero')).toBeInTheDocument()
    expect(screen.getByText('Datos que se leen, en orden').nextSibling).toHaveTextContent('5, 7, -1')
  })

  it('trace_table: datos iniciales, y nada si no hay', () => {
    const base = { columnas: ['i'], filas: [{ etiqueta: 'Paso 1' }] }
    const { rerender } = render(
      <TraceTable spec={{ ...base, valores: { v: [3, 7] } }} valor={{}} onChange={() => {}} />
    )
    expect(screen.getByText('v = [3, 7]')).toBeInTheDocument()
    rerender(<TraceTable spec={base} valor={{}} onChange={() => {}} />)
    expect(screen.queryByText('Datos iniciales')).not.toBeInTheDocument()
  })
})
