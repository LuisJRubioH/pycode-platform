import { beforeEach, describe, it, expect, vi } from 'vitest'
import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import CapstoneDetail from './CapstoneDetail'

const getMock = vi.fn()
const postMock = vi.fn()
const correrTests = vi.fn()
vi.mock('../services/api', () => ({
  api: {
    get: (...args: unknown[]) => getMock(...args),
    post: (...args: unknown[]) => postMock(...args),
  },
}))
vi.mock('../sandbox/PyodideSandbox', () => ({
  getSandbox: () => ({ init: async () => {}, runCapstoneTests: correrTests }),
}))

const detalle = {
  id: 5,
  slug: 'track-5-nebula-rag',
  track: 'track-5',
  title: 'Nebula RAG: el asistente completo',
  short_description: 'Asistente completo.',
  description: '## Contexto\n\nTodas reciben `llm_fn`.',
  requirements: [{ id: 'R4', text: 'Devuelve `NO_SE` **sin llamar al LLM**.' }],
  starter_files: [{ path: 'nebula.py', editable: true, content: 'pass\n' }],
  tests_total: 10,
  estimated_hours: 14,
  difficulty: 'advanced',
  order_index: 5,
}

describe('CapstoneDetail — Markdown en enunciado y requisitos', () => {
  it('renderiza el codigo y las negritas en vez de mostrar los signos', async () => {
    getMock.mockImplementation((path: string) =>
      Promise.resolve(
        path.endsWith('/my-submission')
          ? { ok: false, status: 404, json: async () => ({}) }
          : { ok: true, json: async () => detalle },
      ),
    )
    render(
      <MemoryRouter initialEntries={['/capstones/track-5-nebula-rag']}>
        <Routes>
          <Route path="/capstones/:slug" element={<CapstoneDetail />} />
        </Routes>
      </MemoryRouter>,
    )

    expect(await screen.findByRole('heading', { name: 'Contexto' })).toBeInTheDocument()
    expect(screen.getByText('llm_fn').tagName).toBe('CODE')
    // Requisito: sin Markdown se veia "`NO_SE` **sin llamar al LLM**" literal.
    expect(screen.getByText('NO_SE').tagName).toBe('CODE')
    expect(screen.getByText('sin llamar al LLM').tagName).toBe('STRONG')
    expect(screen.queryByText(/\*\*/)).not.toBeInTheDocument()
  })
})

describe('CapstoneDetail — el trabajo no se pierde', () => {
  const token = (sub: string) => `x.${btoa(JSON.stringify({ sub }))}.x`
  const envio = {
    id: 1,
    capstone_id: 5,
    status: 'failed',
    tests_passed: 3,
    tests_total: 10,
    test_results: [],
    files: { 'nebula.py': 'enviado\n' },
    created_at: '2026-01-01T00:00:00',
  }

  function abrir(sub: object | null = null, estado = 404, proyecto: object = detalle) {
    getMock.mockImplementation((path: string) => {
      if (path.endsWith('/hidden-tests'))
        return Promise.resolve({ ok: true, json: async () => ({ tests: [] }) })
      if (path.endsWith('/my-submission'))
        return Promise.resolve({ ok: !!sub, status: sub ? 200 : estado, json: async () => sub })
      return Promise.resolve({ ok: true, json: async () => proyecto })
    })
    return render(
      <MemoryRouter initialEntries={['/capstones/track-5-nebula-rag']}>
        <Routes>
          <Route path="/capstones/:slug" element={<CapstoneDetail />} />
        </Routes>
      </MemoryRouter>,
    )
  }

  async function escribir(texto: string) {
    fireEvent.click(await screen.findByRole('button', { name: /^Editar$/ }))
    fireEvent.change(screen.getByLabelText('Editar nebula.py'), { target: { value: texto } })
  }
  const codigo = () => document.querySelector('pre code, textarea')
  const contenido = () => {
    const el = codigo()
    return el instanceof HTMLTextAreaElement ? el.value : el?.textContent
  }

  beforeEach(() => {
    localStorage.clear()
    localStorage.setItem('pycode_access_token', token('7'))
    postMock.mockReset()
    correrTests.mockReset()
  })

  it('al recargar sigue el borrador, y otra cuenta no lo ve', async () => {
    const vista = abrir()
    await escribir('mi codigo')
    vista.unmount()

    const otra = abrir()
    expect(await screen.findByText('mi codigo')).toBeInTheDocument()
    otra.unmount()

    localStorage.setItem('pycode_access_token', token('8'))
    abrir()
    await screen.findByText('nebula.py')
    expect(contenido()).toBe('pass\n')
  })

  it('sin borrador abre el ultimo envio', async () => {
    abrir(envio)
    await screen.findByText('nebula.py')
    expect(contenido()).toBe('enviado\n')
    expect(screen.queryByRole('button', { name: 'Abrir mi último envío' })).toBeNull()
  })

  it('se puede pasar del borrador al ultimo envio y volver', async () => {
    abrir(envio)
    await escribir('borrador')
    fireEvent.click(screen.getByRole('button', { name: 'Abrir mi último envío' }))
    expect(contenido()).toBe('enviado\n')
    fireEvent.click(screen.getByRole('button', { name: 'Volver a mi borrador' }))
    expect(contenido()).toBe('borrador')
  })

  it('al enviar borra el borrador, salvo que se haya seguido editando', async () => {
    postMock.mockResolvedValue({ ok: true, json: async () => ({ ...envio, files: undefined }) })
    correrTests.mockResolvedValueOnce({ passed: 3, total: 10, verdicts: [] })
    abrir()
    await escribir('version 1')
    fireEvent.click(screen.getByRole('button', { name: /Enviar capstone/ }))
    await waitFor(() => expect(localStorage).toHaveLength(1)) // solo el token

    let terminar!: (r: object) => void
    correrTests.mockReturnValueOnce(new Promise((r) => (terminar = r)))
    fireEvent.click(screen.getByRole('button', { name: /Enviar capstone/ }))
    await waitFor(() => expect(correrTests).toHaveBeenCalledTimes(2))
    fireEvent.change(screen.getByLabelText('Editar nebula.py'), { target: { value: 'version 2' } })
    terminar({ passed: 3, total: 10, verdicts: [] })
    await waitFor(() => expect(postMock).toHaveBeenCalledTimes(2))
    await screen.findByRole('button', { name: 'Abrir mi último envío' })
    expect(localStorage).toHaveLength(2)
    expect(contenido()).toBe('version 2')
  })

  it('avisa si no pudo cargar el ultimo envio', async () => {
    abrir(null, 500)
    expect(await screen.findByRole('alert')).toHaveTextContent('No pudimos cargar tu último envío')
  })

  it('avisa si el navegador no deja guardar', async () => {
    abrir()
    const guardar = vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('lleno')
    })
    await escribir('x')
    guardar.mockRestore()
    expect(screen.getByRole('alert')).toHaveTextContent('no pudo guardar tus cambios')
  })

  it('«Descargar todos» baja lo editado', async () => {
    const dos = { ...detalle, starter_files: [...detalle.starter_files, { path: 'b.py', editable: true, content: 'b' }] }
    abrir(null, 404, dos)
    const partes: string[] = []
    vi.stubGlobal('Blob', class { constructor(p: string[]) { partes.push(p[0]) } })
    URL.createObjectURL = () => 'blob:x'
    URL.revokeObjectURL = () => {}
    const click = vi.spyOn(HTMLAnchorElement.prototype, 'click').mockImplementation(() => {})
    fireEvent.click((await screen.findAllByRole('button', { name: /^Editar$/ }))[0])
    fireEvent.change(screen.getByLabelText('Editar nebula.py'), { target: { value: 'editado' } })
    fireEvent.click(screen.getByRole('button', { name: /Descargar todos/ }))
    expect(partes).toEqual(['editado', 'b'])
    click.mockRestore()
    vi.unstubAllGlobals()
  })
})
