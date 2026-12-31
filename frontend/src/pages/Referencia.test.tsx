import { configure, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import App from '../App'

const { getMock } = vi.hoisted(() => ({ getMock: vi.fn() }))
vi.mock('../services/api', () => ({
  api: { get: getMock, post: vi.fn(), put: vi.fn(), delete: vi.fn() },
}))
// Monaco no corre en jsdom: basta saber que el codigo llego al editor.
vi.mock('./CodeEditor', () => ({
  default: function Editor() {
    const { pathname, search } = useLocation()
    return <pre>{`editor: ${pathname}${search}`}</pre>
  },
}))

const entrada = (slug: string, titulo: string, firma = '') => ({
  slug,
  titulo,
  tipo: 'metodo',
  firma,
  resumen: 'Usa `d` con **cuidado**.',
  parametros: [{ nombre: 'clave', explicacion: 'La clave.' }],
  devuelve: 'El valor.',
  desde: '',
  costo: 'O(1)',
  ejemplos: [{ titulo: `Ejemplo de ${slug}`, codigo: `print("${slug}")\n`, salida: `${slug}\n` }],
  notas: [],
  ver_tambien: [],
  usado_en: [{ tipo: 'proyecto', slug: 'p1', titulo: 'Proyecto uno' }],
})
const DICCIONARIOS = {
  tema: { slug: 'diccionarios', titulo: 'Diccionarios (dict)', resumen: 'Pares clave valor.' },
  entradas: [entrada('get', 'get()'), entrada('setdefault', 'setdefault()', 'd.setdefault(k)')],
}
const INDICE = [
  {
    tema: 'diccionarios',
    titulo: 'Diccionarios (dict)',
    grupos: [
      {
        titulo: 'Métodos',
        entradas: DICCIONARIOS.entradas.map(({ slug, titulo, tipo }) => ({ slug, titulo, tipo })),
      },
    ],
  },
]

// La pagina se carga con React.lazy: la primera vez tarda mas de un segundo.
configure({ asyncUtilTimeout: 5000 })

const abrir = (ruta: string) =>
  render(
    <MemoryRouter initialEntries={[ruta]}>
      <App />
    </MemoryRouter>
  )

describe('Referencia', () => {
  beforeEach(() => {
    getMock.mockReset()
    getMock.mockImplementation(async (url: string) => ({
      ok: true,
      json: async () => (url === '/referencia' ? INDICE : DICCIONARIOS),
    }))
  })

  it('abre un tema, elige una entrada y el panel sigue abierto al avanzar', async () => {
    const user = userEvent.setup()
    abrir('/referencia')

    const tema = await screen.findByRole('button', { name: 'Diccionarios (dict)' })
    expect(tema).toHaveAttribute('aria-expanded', 'false')
    await user.click(tema)
    await user.click(screen.getByRole('button', { name: /Métodos/ }))
    await user.click(screen.getByRole('link', { name: 'get()' }))

    expect(await screen.findByRole('heading', { level: 1, name: 'get()' })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'get()' })).toHaveAttribute('aria-current', 'page')

    await user.click(screen.getByRole('link', { name: /Siguiente: setdefault/ }))

    expect(
      await screen.findByRole('heading', { level: 1, name: 'setdefault()' })
    ).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /Métodos/ })).toHaveAttribute('aria-expanded', 'true')
    // La pagina no se vuelve a montar: el indice se pide una sola vez.
    expect(getMock.mock.calls.filter(([url]) => url === '/referencia')).toHaveLength(1)
  })

  it('la URL abre el panel en su entrada', async () => {
    abrir('/referencia/diccionarios/setdefault')

    expect(
      await screen.findByRole('heading', { level: 1, name: 'setdefault()' })
    ).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'setdefault()' })).toHaveAttribute(
      'aria-current',
      'page'
    )
    expect(screen.getByRole('link', { name: 'Proyecto uno' })).toHaveAttribute(
      'href',
      '/capstones/p1'
    )
  })

  it('un ejercicio guarda la solucion hasta que se pide', async () => {
    const ejercicio = { ...entrada('ejercicio-contar', 'Ejercicio: contar'), tipo: 'ejercicio' }
    const indice = [
      { ...INDICE[0], grupos: [{ titulo: 'Práctica', entradas: [ejercicio] }] },
    ]
    getMock.mockImplementation(async (url: string) => ({
      ok: true,
      json: async () =>
        url === '/referencia' ? indice : { ...DICCIONARIOS, entradas: [ejercicio] },
    }))
    abrir('/referencia/diccionarios/ejercicio-contar')

    const solucion = (await screen.findByText('Ver una solución')).closest('details')
    expect(solucion).not.toHaveAttribute('open')
    expect(within(solucion!).getByText('ejercicio-contar')).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Resolver en el editor' })).toHaveAttribute(
      'href',
      '/editor?desde=%2Freferencia%2Fdiccionarios%2Fejercicio-contar'
    )
  })

  it('busca "setdefault" y abre el resultado', async () => {
    const user = userEvent.setup()
    abrir('/referencia')

    await user.type(await screen.findByRole('searchbox'), 'setdefault')
    const resultados = screen.getByRole('list', { name: 'Resultados' })
    expect(within(resultados).getAllByRole('link')).toHaveLength(1)
    await user.click(within(resultados).getByRole('link', { name: /setdefault\(\)/ }))

    expect(
      await screen.findByRole('heading', { level: 1, name: 'setdefault()' })
    ).toBeInTheDocument()
  })

  it('"Probar en el editor" es un enlace que identifica el ejemplo', async () => {
    const user = userEvent.setup()
    abrir('/referencia/diccionarios/get')

    const enlace = await screen.findByRole('link', { name: 'Probar en el editor' })
    expect(enlace).toHaveAttribute('href', '/editor?ref=diccionarios/get&ejemplo=0')
    await user.click(enlace)

    expect(
      await screen.findByText('editor: /editor?ref=diccionarios/get&ejemplo=0')
    ).toBeInTheDocument()
  })

  it('avisa si la entrada no existe', async () => {
    abrir('/referencia/diccionarios/nada')

    expect(await screen.findByRole('alert')).toHaveTextContent('no existe')
  })
})
