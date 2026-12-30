// Temas del editor. Cada uno da un color a cada categoría del resaltador propio
// (`python.ts`) y todos los textos llegan a 4.5:1 sobre su fondo (lo comprueba
// `temas.test.ts`). El color de selección es el original de cada tema.
//
// Paletas de origen:
//
// - One Dark: https://github.com/atom/one-dark-syntax
//   Licencia MIT, "Copyright (c) 2016 GitHub Inc."
//   Modificado: operadores en rojo; comentario, operador y llaves de f-string
//   aclarados hasta 4.5:1.
//
// - Monokai, tal como la distribuye VS Code:
//   https://github.com/microsoft/vscode/tree/main/extensions/theme-monokai
//   Licencia MIT, "Copyright (c) 2015 - present Microsoft Corporation". Según su
//   `cgmanifest.json` los colores vienen de Colorsublime-Themes, que ahí no
//   declara ninguna licencia.
//   Modificado: operadores en naranja; comentario, palabra clave y llaves de
//   f-string aclarados hasta 4.5:1.
//
// - Dracula: https://spec.draculatheme.com/
//   Licencia MIT, "Copyright (c) 2023 Dracula Theme".
//   Modificado: operadores en rojo; comentario aclarado hasta 4.5:1.
//
// "Claro" y "Alto contraste" heredan de `vs` y `hc-black` de Monaco y solo
// cambian los colores del código.
import type { Monaco } from '@monaco-editor/react'
import type { editor } from 'monaco-editor'
import { PYTHON_ID, configuracionPython, lenguajePython } from './python'

export interface Paleta {
  fondo: string
  texto: string
  comentario: string
  palabraClave: string
  operador: string
  constante: string
  numero: string
  incorporada: string
  funcion: string
  clase: string
  self: string
  cadena: string
  // Secuencias de escape (`\n`, `{{`).
  escape: string
  // Llaves de interpolación y formato de las f-strings.
  interpolacion: string
}

export interface TemaEditor {
  id: string
  nombre: string
  base: editor.BuiltinTheme
  paleta: Paleta
  comentarioEnCursiva?: boolean
  // Colores de la interfaz del editor; lo que falte lo pone `base`.
  interfaz: Record<string, string>
}

function temaOscuro(
  id: string,
  nombre: string,
  paleta: Paleta,
  seleccion: string,
  lineaActual: string,
  extra: Partial<TemaEditor> = {}
): TemaEditor {
  return {
    id,
    nombre,
    base: 'vs-dark',
    paleta,
    interfaz: {
      'editor.background': paleta.fondo,
      'editor.foreground': paleta.texto,
      'editor.selectionBackground': seleccion,
      'editor.lineHighlightBackground': lineaActual,
      'editorLineNumber.foreground': paleta.comentario,
      'editorCursor.foreground': paleta.texto,
    },
    ...extra,
  }
}

const ONE_DARK = temaOscuro(
  'pycode-one-dark',
  'One Dark',
  {
    fondo: '#282C34',
    texto: '#ABB2BF',
    comentario: '#8F939C',
    palabraClave: '#C678DD',
    operador: '#E17079',
    constante: '#D19A66',
    numero: '#D19A66',
    incorporada: '#56B6C2',
    funcion: '#61AFEF',
    clase: '#E5C07B',
    self: '#D19A66',
    cadena: '#98C379',
    escape: '#CE7C74',
    interpolacion: '#CE7C74',
  },
  '#3E4451',
  '#99BBFF0A',
  { comentarioEnCursiva: true }
)

const MONOKAI = temaOscuro(
  'pycode-monokai',
  'Monokai',
  {
    fondo: '#272822',
    texto: '#F8F8F2',
    comentario: '#928E7B',
    palabraClave: '#FA4989',
    operador: '#FD971F',
    constante: '#AE81FF',
    numero: '#AE81FF',
    incorporada: '#66D9EF',
    funcion: '#A6E22E',
    clase: '#A6E22E',
    self: '#FD971F',
    cadena: '#E6DB74',
    escape: '#FA4989',
    interpolacion: '#FA4989',
  },
  '#49483E',
  '#3E3D32'
)

const DRACULA = temaOscuro(
  'pycode-dracula',
  'Dracula',
  {
    fondo: '#282A36',
    texto: '#F8F8F2',
    comentario: '#8390B7',
    palabraClave: '#FF79C6',
    operador: '#FF5555',
    constante: '#BD93F9',
    numero: '#FFB86C',
    incorporada: '#8BE9FD',
    funcion: '#50FA7B',
    clase: '#8BE9FD',
    self: '#BD93F9',
    cadena: '#F1FA8C',
    escape: '#FF79C6',
    interpolacion: '#FF79C6',
  },
  '#44475A',
  '#44475A55'
)

const CLARO: TemaEditor = {
  id: 'pycode-claro',
  nombre: 'Claro',
  base: 'vs',
  paleta: {
    fondo: '#FFFFFF',
    texto: '#000000',
    comentario: '#008000',
    palabraClave: '#0000FF',
    operador: '#AF00DB',
    constante: '#0070C1',
    numero: '#A04900',
    incorporada: '#267F99',
    funcion: '#795E26',
    clase: '#5B3CC4',
    self: '#5F6368',
    cadena: '#A31515',
    escape: '#811F3F',
    interpolacion: '#C2185B',
  },
  interfaz: {},
}

const CONTRASTE: TemaEditor = {
  id: 'pycode-contraste',
  nombre: 'Alto contraste',
  base: 'hc-black',
  paleta: {
    fondo: '#000000',
    texto: '#FFFFFF',
    comentario: '#9AA5B1',
    palabraClave: '#569CD6',
    operador: '#FF6B6B',
    constante: '#4FC1FF',
    numero: '#B5CEA8',
    incorporada: '#4EC9B0',
    funcion: '#DCDCAA',
    clase: '#D98CD3',
    self: '#C8C8C8',
    cadena: '#CE9178',
    escape: '#FFA040',
    interpolacion: '#FFD700',
  },
  interfaz: {},
}

export const TEMAS_EDITOR: TemaEditor[] = [ONE_DARK, MONOKAI, DRACULA, CLARO, CONTRASTE]

export const TEMA_POR_DEFECTO = ONE_DARK.id

export const CLAVE_TEMA = 'pycode:editor:tema'

export const buscarTema = (id: string | null): TemaEditor =>
  TEMAS_EDITOR.find((t) => t.id === id) ?? ONE_DARK

/** El tema que la persona eligio, o `null` si no ha elegido ninguno. */
export function temaElegido(): string | null {
  try {
    const id = localStorage.getItem(CLAVE_TEMA)
    return TEMAS_EDITOR.some((t) => t.id === id) ? id : null
  } catch {
    return null
  }
}

/** Sin eleccion propia, el editor acompana al modo de la pagina. */
export const temaPorModo = (modo: 'claro' | 'oscuro'): string =>
  modo === 'oscuro' ? ONE_DARK.id : CLARO.id

export function cargarTema(): string {
  try {
    return buscarTema(localStorage.getItem(CLAVE_TEMA)).id
  } catch {
    return TEMA_POR_DEFECTO
  }
}

export function guardarTema(id: string): void {
  try {
    localStorage.setItem(CLAVE_TEMA, id)
  } catch {
    // Modo privado o almacenamiento lleno: el tema vale para esta sesión.
  }
}

export function definicionDeTema(tema: TemaEditor): editor.IStandaloneThemeData {
  const p = tema.paleta
  const regla = (token: string, color: string, fontStyle = '') => ({
    token,
    foreground: color.slice(1),
    fontStyle,
  })
  return {
    base: tema.base,
    // Los temas claros y de alto contraste heredan lo que no es código; los
    // oscuros traen su paleta completa.
    inherit: tema.base !== 'vs-dark',
    rules: [
      regla('', p.texto),
      regla('identifier', p.texto),
      regla('delimiter', p.texto),
      regla('comment', p.comentario, tema.comentarioEnCursiva ? 'italic' : ''),
      regla('keyword', p.palabraClave),
      regla('operator', p.operador),
      regla('constant', p.constante),
      regla('number', p.numero),
      regla('support', p.incorporada),
      regla('entity.function', p.funcion),
      regla('entity.class', p.clase),
      regla('variable.self', p.self, 'italic'),
      regla('string', p.cadena),
      regla('string.escape', p.escape),
      regla('interp', p.interpolacion),
    ],
    colors: tema.interfaz,
  }
}

/**
 * Registra el lenguaje y los temas antes de que se cree el editor (`beforeMount`),
 * para que el primer pintado ya salga con sus colores.
 */
export function prepararMonaco(monaco: Monaco): void {
  for (const tema of TEMAS_EDITOR) {
    monaco.editor.defineTheme(tema.id, definicionDeTema(tema))
  }
  // Volver al editor no vuelve a cargar Monaco: el lenguaje ya está.
  if (monaco.languages.getLanguages().some((l: { id: string }) => l.id === PYTHON_ID)) return
  monaco.languages.register({ id: PYTHON_ID })
  monaco.languages.setLanguageConfiguration(PYTHON_ID, configuracionPython(monaco))
  monaco.languages.setMonarchTokensProvider(PYTHON_ID, lenguajePython)
}
