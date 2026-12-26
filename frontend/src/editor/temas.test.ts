import { beforeEach, describe, expect, it, vi } from 'vitest'
import { PYTHON_ID } from './python'
import {
  CLAVE_TEMA,
  TEMAS_EDITOR,
  TEMA_POR_DEFECTO,
  cargarTema,
  definicionDeTema,
  guardarTema,
  prepararMonaco,
  type Paleta,
} from './temas'

const luminancia = (hex: string) => {
  const [r, g, b] = [1, 3, 5]
    .map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

const contraste = (a: string, b: string) => {
  const [alta, baja] = [luminancia(a), luminancia(b)].sort((x, y) => y - x)
  return (alta + 0.05) / (baja + 0.05)
}

// Categorias que el alumno tiene que distinguir por color.
const CATEGORIAS: (keyof Paleta)[] = [
  'palabraClave',
  'operador',
  'constante',
  'incorporada',
  'cadena',
  'interpolacion',
  'numero',
  'comentario',
  'funcion',
  'self',
]

// Coincidencias que vienen de las paletas originales.
const COMPARTIDOS: Record<string, string[]> = {
  'pycode-one-dark': ['constante=numero', 'constante=self', 'numero=self'],
  'pycode-monokai': ['constante=numero', 'palabraClave=interpolacion', 'operador=self'],
  'pycode-dracula': ['palabraClave=interpolacion', 'constante=self'],
}

describe('temas del editor', () => {
  it('ofrece los cinco temas, con One Dark por defecto y sin vs-dark', () => {
    expect(TEMAS_EDITOR.map((t) => t.nombre)).toEqual([
      'One Dark',
      'Monokai',
      'Dracula',
      'Claro',
      'Alto contraste',
    ])
    expect(TEMA_POR_DEFECTO).toBe('pycode-one-dark')
    expect(TEMAS_EDITOR.map((t) => t.id)).not.toContain('vs-dark')
  })

  describe.each(TEMAS_EDITOR)('$nombre', (tema) => {
    const definicion = definicionDeTema(tema)

    it('todo color de texto llega a 4.5:1 sobre el fondo', () => {
      for (const regla of definicion.rules) {
        const ratio = contraste(`#${regla.foreground}`, tema.paleta.fondo)
        expect(ratio, `${regla.token || '(texto)'} #${regla.foreground}`).toBeGreaterThanOrEqual(4.5)
      }
    })

    it('tiene regla para cada categoria del resaltador', () => {
      expect(definicion.rules.map((r) => r.token)).toEqual(
        expect.arrayContaining([
          'comment',
          'keyword',
          'operator',
          'constant',
          'number',
          'support',
          'entity.function',
          'entity.class',
          'variable.self',
          'string',
          'string.escape',
          'interp',
          'identifier',
          'delimiter',
        ])
      )
    })

    it('da un color distinto a cada categoria, salvo las coincidencias originales', () => {
      const iguales: string[] = []
      CATEGORIAS.forEach((a, i) => {
        for (const b of CATEGORIAS.slice(i + 1)) {
          if (tema.paleta[a] === tema.paleta[b]) iguales.push(`${a}=${b}`)
        }
      })
      expect(iguales.sort()).toEqual([...(COMPARTIDOS[tema.id] ?? [])].sort())
      // Y ninguna categoria se confunde con el texto corriente.
      for (const c of CATEGORIAS) expect(tema.paleta[c], c).not.toBe(tema.paleta.texto)
    })
  })

  it('los oscuros no heredan colores de codigo; claro y contraste si la base', () => {
    const heredan = TEMAS_EDITOR.map((t) => [t.base, definicionDeTema(t).inherit])
    expect(heredan).toEqual([
      ['vs-dark', false],
      ['vs-dark', false],
      ['vs-dark', false],
      ['vs', true],
      ['hc-black', true],
    ])
  })
})

describe('preferencia de tema', () => {
  beforeEach(() => {
    localStorage.clear()
    vi.restoreAllMocks()
  })

  it('guarda y recupera el tema elegido', () => {
    guardarTema('pycode-dracula')
    expect(localStorage.getItem(CLAVE_TEMA)).toBe('pycode-dracula')
    expect(cargarTema()).toBe('pycode-dracula')
  })

  it.each([null, 'vs-dark', 'light', 'basura'])('con %s guardado usa One Dark', (valor) => {
    if (valor) localStorage.setItem(CLAVE_TEMA, valor)
    expect(cargarTema()).toBe(TEMA_POR_DEFECTO)
  })

  it('sin almacenamiento no falla', () => {
    vi.spyOn(Storage.prototype, 'getItem').mockImplementation(() => {
      throw new Error('bloqueado')
    })
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('bloqueado')
    })
    expect(cargarTema()).toBe(TEMA_POR_DEFECTO)
    expect(() => guardarTema('pycode-monokai')).not.toThrow()
  })
})

describe('prepararMonaco', () => {
  it('registra el lenguaje propio una sola vez y define los temas', () => {
    const lenguajes: { id: string }[] = [{ id: 'python' }]
    const monaco = {
      editor: { defineTheme: vi.fn() },
      languages: {
        IndentAction: { Indent: 1 },
        getLanguages: () => lenguajes,
        register: vi.fn((l: { id: string }) => lenguajes.push(l)),
        setLanguageConfiguration: vi.fn(),
        setMonarchTokensProvider: vi.fn(),
      },
    }
    const preparar = () => prepararMonaco(monaco as unknown as Parameters<typeof prepararMonaco>[0])
    preparar()
    preparar()
    expect(monaco.editor.defineTheme).toHaveBeenCalledTimes(2 * TEMAS_EDITOR.length)
    expect(monaco.languages.register).toHaveBeenCalledTimes(1)
    expect(monaco.languages.setMonarchTokensProvider).toHaveBeenCalledTimes(1)
    // Nunca sobre `python`: su contribucion diferida lo pisaria.
    expect(monaco.languages.setMonarchTokensProvider.mock.calls[0][0]).toBe(PYTHON_ID)
    expect(PYTHON_ID).not.toBe('python')
  })
})
