import { beforeEach, describe, expect, it, vi } from 'vitest'
import { fireEvent, render, screen, waitFor, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { aIpynb, mover, type Celda } from '../components/cuaderno/cuaderno'
import { SandboxAbortedError } from '../sandbox/watchdog'
import Cuaderno from './Cuaderno'

const falso = vi.hoisted(() => ({
  runCell: vi.fn(),
  reiniciarCeldas: vi.fn(async () => {}),
  abortRun: vi.fn(),
  dispose: vi.fn(),
  get: vi.fn(),
}))
vi.mock('../sandbox/PyodideSandbox', () => ({
  PyodideSandbox: class {
    runCell = falso.runCell
    reiniciarCeldas = falso.reiniciarCeldas
    abortRun = falso.abortRun
    dispose = falso.dispose
  },
  getSandbox: vi.fn(),
}))
vi.mock('../services/api', () => ({ api: { get: (...a: unknown[]) => falso.get(...a) } }))
vi.mock('@monaco-editor/react', () => ({
  default: ({
    value,
    onChange,
    options,
  }: {
    value: string
    onChange: (v: string) => void
    options: { ariaLabel: string }
  }) => (
    <textarea aria-label={options.ariaLabel} value={value} onChange={(e) => onChange(e.target.value)} />
  ),
}))

const CUADERNO = {
  slug: 'prueba',
  titulo: 'Cuaderno de prueba',
  resumen: 'Resumen.',
  celdas: [
    { id: 't', tipo: 'texto', modo: 'fija', fuente: 'La pérdida es $w^2$.' },
    { id: 'a', tipo: 'codigo', modo: 'fija', fuente: 'x = 1' },
    { id: 'b', tipo: 'codigo', modo: 'completar', fuente: 'y = ...' },
    { id: 'c', tipo: 'codigo', modo: 'fija', fuente: 'print(y)' },
  ],
}
const bien = { ok: true, stdout: '', stderr: '', images: [], durationMs: 1, timedOut: false }

async function abrir() {
  falso.get.mockResolvedValue({ ok: true, json: async () => CUADERNO })
  render(
    <MemoryRouter initialEntries={['/cuadernos/prueba']}>
      <Routes>
        <Route path="/cuadernos/:slug" element={<Cuaderno />} />
      </Routes>
    </MemoryRouter>,
  )
  await screen.findByRole('heading', { name: 'Cuaderno de prueba' })
}
const celda = (nombre: string) => within(screen.getByRole('region', { name: nombre }))
const pulsar = (nombre: string | RegExp) => fireEvent.click(screen.getByRole('button', { name: nombre }))

describe('Cuaderno', () => {
  beforeEach(() => {
    falso.runCell.mockReset().mockResolvedValue(bien)
    falso.reiniciarCeldas.mockClear()
  })

  it('dibuja las formulas y no deja editar ni borrar las celdas fijas', async () => {
    await abrir()
    expect(document.querySelector('math')).not.toBeNull()
    expect(screen.getAllByRole('textbox')).toHaveLength(1)
    expect(screen.queryByRole('button', { name: /^Borrar/ })).toBeNull()
  })

  it('«Ejecutar todo» parte de cero, va en orden y para en el primer error', async () => {
    falso.runCell
      .mockResolvedValueOnce({ ...bien, valor: '1' })
      .mockResolvedValueOnce({ ...bien, ok: false, stderr: 'NameError: y' })
    await abrir()
    pulsar('Ejecutar todo')
    expect(await screen.findByText('NameError: y')).toBeInTheDocument()
    expect(falso.reiniciarCeldas).toHaveBeenCalledOnce()
    expect(falso.runCell.mock.calls.map((c) => c[0])).toEqual(['x = 1', 'y = ...'])
    expect(celda('Código 1').getByText('[1]')).toBeInTheDocument()
    expect(celda('Código 3').getByText('[ ]')).toBeInTheDocument()
  })

  it('ejecuta lo que el alumno escribio, tambien con Mayus+Enter', async () => {
    await abrir()
    const editor = screen.getByLabelText('Editar Código 2')
    fireEvent.change(editor, { target: { value: 'y = 5' } })
    fireEvent.keyDown(editor, { key: 'Enter', shiftKey: true })
    await waitFor(() => expect(falso.runCell).toHaveBeenCalledWith('y = 5'))
  })

  it('una tabla se muestra sin el HTML peligroso', async () => {
    falso.runCell.mockResolvedValue({
      ...bien,
      valor: 'df',
      valorHtml:
        '<style>*{display:none}</style><table><tr><td onclick="x()">1<img src=x onerror="x()"><a href="//malo">z</a></td></tr></table>',
    })
    await abrir()
    pulsar('Ejecutar Código 1')
    const tabla = await screen.findByRole('table')
    expect(tabla.outerHTML).toBe('<table><tbody><tr><td>1z</td></tr></tbody></table>')
    expect(tabla.parentElement?.querySelector('style, img, a')).toBeNull()
  })

  it('al detener conserva el codigo y avisa de las variables', async () => {
    await abrir()
    pulsar('Ejecutar Código 1')
    await celda('Código 1').findByText('[1]')
    falso.runCell.mockRejectedValueOnce(new SandboxAbortedError())
    pulsar('Ejecutar Código 2')
    expect(await screen.findByText(/Las variables se borraron/)).toBeInTheDocument()
    expect(celda('Código 1').getByText('[ ]')).toBeInTheDocument()
    expect(screen.getByLabelText('Editar Código 2')).toHaveValue('y = ...')
    expect(screen.getByRole('button', { name: 'Ejecutar todo' })).toBeEnabled()
  })

  it('agrega, borra y recupera una celda propia', async () => {
    await abrir()
    pulsar('Agregar código debajo de Código 1')
    fireEvent.change(screen.getByLabelText('Editar Código 2'), { target: { value: 'mia' } })
    pulsar('Borrar Código 2')
    expect(screen.getByLabelText('Editar Código 2')).toHaveValue('y = ...')
    pulsar('Deshacer')
    expect(screen.getByLabelText('Editar Código 2')).toHaveValue('mia')
  })

  it('«Código inicial» se puede deshacer', async () => {
    await abrir()
    const editor = () => screen.getByLabelText('Editar Código 2')
    expect(screen.queryByRole('button', { name: 'Código inicial' })).toBeNull()
    fireEvent.change(editor(), { target: { value: 'y = 7' } })
    pulsar('Código inicial')
    expect(editor()).toHaveValue('y = ...')
    pulsar('Deshacer')
    expect(editor()).toHaveValue('y = 7')
  })

  it('dice si el cuaderno no existe', async () => {
    falso.get.mockResolvedValue({ ok: false, status: 404 })
    render(
      <MemoryRouter>
        <Cuaderno />
      </MemoryRouter>,
    )
    expect(await screen.findByRole('alert')).toHaveTextContent('Este cuaderno no existe')
  })
})

describe('celdas', () => {
  const celdas: Celda[] = [
    { id: 'a', tipo: 'texto', modo: 'fija', fuente: '# Hola\n\nfin' },
    { id: 'b', tipo: 'codigo', modo: 'completar', fuente: 'x = 1\nx' },
  ]

  it('mover no se sale de los extremos', () => {
    expect(mover(celdas, 'a', -1)).toBe(celdas)
    expect(mover(celdas, 'a', 1).map((c) => c.id)).toEqual(['b', 'a'])
  })

  it('el .ipynb descargado es valido y conserva el texto', () => {
    const nb = JSON.parse(aIpynb('T', 'R', celdas))
    expect([nb.nbformat, nb.nbformat_minor]).toEqual([4, 5])
    expect(nb.cells[0].source).toEqual(['# Hola\n', '\n', 'fin'])
    expect(nb.cells[1]).toEqual({
      cell_type: 'code',
      execution_count: null,
      outputs: [],
      id: 'b',
      metadata: { tags: ['completar'] },
      source: ['x = 1\n', 'x'],
    })
  })
})
