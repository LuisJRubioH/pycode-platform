import { configure, render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, useLocation } from 'react-router-dom'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import App from '../App'

const { getMock, runTests } = vi.hoisted(() => ({ getMock: vi.fn(), runTests: vi.fn() }))
vi.mock('../services/api', () => ({
  api: { get: getMock, post: vi.fn(), put: vi.fn(), delete: vi.fn() },
}))
vi.mock('../sandbox', async (original) => ({
  ...(await original<typeof import('../sandbox')>()),
  getSandbox: () => ({ runTests }),
}))
vi.mock('../components/cuaderno/EditorCelda', () => ({
  default: ({ valor, etiqueta, onCambio }: { valor: string; etiqueta: string; onCambio: (v: string) => void }) => (
    <textarea aria-label={etiqueta} value={valor} onChange={(e) => onCambio(e.target.value)} />
  ),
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
    bloque: 'Python',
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

  describe('ejercicio con comprobación', () => {
    const ejercicio = {
      ...entrada('ejercicio-doble', 'Ejercicio: el doble'),
      tipo: 'ejercicio',
      ejemplos: [],
      ejercicio: { inicial: 'def doble(x):\n    pass\n', tests: 'assert doble(2) == 4\n' },
    }
    const NUMPY = {
      tema: { slug: 'numpy', titulo: 'NumPy', resumen: '' },
      entradas: [ejercicio],
    }
    const indice = [
      ...INDICE,
      {
        tema: 'numpy',
        titulo: 'NumPy',
        bloque: 'Python para ciencia de datos',
        grupos: [{ titulo: 'Lo básico', entradas: [ejercicio] }],
      },
    ]

    beforeEach(() => {
      runTests.mockReset()
      getMock.mockImplementation(async (url: string) => ({
        ok: true,
        json: async () =>
          url === '/referencia'
            ? indice
            : url.endsWith('/solucion')
              ? { solucion: 'def doble(x):\n    return 2 * x\n' }
              : NUMPY,
      }))
    })

    it('separa los temas en dos bloques', async () => {
      abrir('/referencia')

      const datos = await screen.findByRole('list', { name: 'Python para ciencia de datos' })
      expect(within(datos).getByRole('button', { name: 'NumPy' })).toBeInTheDocument()
      const python = screen.getByRole('list', { name: 'Python' })
      expect(within(python).queryByRole('button', { name: 'NumPy' })).not.toBeInTheDocument()
    })

    it('dice que falta y, con el codigo corregido, que es correcto', async () => {
      const user = userEvent.setup()
      runTests.mockResolvedValueOnce({
        verdicts: [
          {
            passed: false,
            errorMessage:
              'Traceback (most recent call last):\n  File "<exec>", line 9\nAssertionError: No se cumple: doble(2) == 4',
          },
        ],
      })
      runTests.mockResolvedValueOnce({ verdicts: [{ passed: true }] })
      abrir('/referencia/numpy/ejercicio-doble')

      await user.click(await screen.findByRole('button', { name: 'Comprobar' }))
      expect(await screen.findByText('No se cumple: doble(2) == 4')).toBeInTheDocument()
      expect(screen.queryByText(/Traceback/)).not.toBeInTheDocument()

      const editor = screen.getByRole('textbox', { name: 'Código del ejercicio' })
      await user.clear(editor)
      expect(screen.queryByText('Todavía no')).not.toBeInTheDocument()
      await user.type(editor, 'doble = lambda x: 2 * x')
      await user.click(screen.getByRole('button', { name: 'Comprobar' }))

      expect(await screen.findByText('Correcto')).toBeInTheDocument()
      expect(runTests.mock.calls[1][0]).toBe('doble = lambda x: 2 * x')
      expect(runTests.mock.calls[1][1][0].code).toContain('assert doble(2) == 4')
    })

    it('un error del codigo se ve completo, y una ejecucion cortada tambien avisa', async () => {
      const user = userEvent.setup()
      runTests.mockResolvedValueOnce({
        verdicts: [{ passed: false, errorMessage: 'File "<exec>", line 5\nNameError: y' }],
      })
      runTests.mockRejectedValueOnce(new Error('Se detuvo por tiempo'))
      abrir('/referencia/numpy/ejercicio-doble')

      await user.click(await screen.findByRole('button', { name: 'Comprobar' }))
      expect(await screen.findByText(/Tu código, line 3 NameError: y/)).toBeInTheDocument()
      await user.click(screen.getByRole('button', { name: 'Comprobar' }))
      expect(await screen.findByText('Se detuvo por tiempo')).toBeInTheDocument()
    })

    it('pide la solucion solo al pulsar el boton', async () => {
      const user = userEvent.setup()
      abrir('/referencia/numpy/ejercicio-doble')
      const boton = await screen.findByRole('button', { name: 'Ver solución' })
      const pedidas = () => getMock.mock.calls.filter(([url]) => url.endsWith('/solucion'))
      expect(pedidas()).toHaveLength(0)

      await user.click(boton)

      expect(await screen.findByRole('region', { name: 'Solución' })).toHaveTextContent(
        'return 2 * x'
      )
      expect(pedidas()).toEqual([['/referencia/numpy/ejercicio-doble/solucion']])
    })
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
