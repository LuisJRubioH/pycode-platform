// Resaltador de Python propio para Monaco.
//
// El tokenizador que trae Monaco solo distingue palabra clave, cadena, número y
// comentario: `if`, `True`, `print` o el nombre de una función salen del mismo
// color que el resto. Este separa esas categorías.
//
// Va con un id de lenguaje PROPIO y no sobre `python`: la contribución de
// `python` de Monaco se carga en diferido y, al resolverse, registra su
// tokenizador encima del que hubiera (carrera en la primera carga). Con otro id
// esa contribución no se activa nunca.
import type { Monaco } from '@monaco-editor/react'
import type { languages } from 'monaco-editor'

export const PYTHON_ID = 'python-pycode'

// Identificador de Python 3, con letras fuera de ASCII: sin esto `año_in` se
// partía y `in` salía pintado como operador.
const IDENTIFICADOR = /[\p{L}\p{Nl}_][\p{L}\p{Nl}\p{M}\p{N}\p{Pc}]*/u

const palabras = (texto: string) => texto.split(/\s+/).filter(Boolean)

const CONTROL = palabras(`
  as assert async await break class continue def del elif else except finally
  for from global if import lambda nonlocal pass raise return try while with yield
`)

const OPERADORES_PALABRA = ['and', 'or', 'not', 'in', 'is']

const CONSTANTES = ['True', 'False', 'None', 'NotImplemented', 'Ellipsis']

const INCORPORADAS = palabras(`
  abs aiter all anext any ascii bin bool breakpoint bytearray bytes callable chr
  classmethod compile complex delattr dict dir divmod enumerate eval exec filter
  float format frozenset getattr globals hasattr hash help hex id input int
  isinstance issubclass iter len list locals map max memoryview min next object
  oct open ord pow print property range repr reversed round set setattr slice
  sorted staticmethod str sum super tuple type vars zip
  BaseException Exception ArithmeticError AssertionError AttributeError EOFError
  FileNotFoundError ImportError IndentationError IndexError KeyError
  KeyboardInterrupt LookupError ModuleNotFoundError NameError NotImplementedError
  OSError OverflowError RecursionError RuntimeError StopIteration SyntaxError
  TypeError UnboundLocalError ValueError ZeroDivisionError Warning
`)

type Regla = languages.IMonarchLanguageRule

// ---------------------------------------------------------------------------
// Cadenas
//
// Cada combinación de prefijo y comillas tiene sus propios estados, porque de
// ella depende qué cierra la cadena, si `\n` es un escape y si `{` abre una
// interpolación. Las de comillas simples no pasan de su línea (salvo `\` al
// final): al empezar la siguiente se vuelve a `root`, así una cadena sin cerrar
// mientras se escribe no tiñe el resto del archivo.

interface Cadena {
  nombre: string
  apertura: string
  comillas: string
  triple: boolean
  cruda: boolean
  formateada: boolean
}

const COMILLAS = [
  { sufijo: 'td', comillas: '"""' },
  { sufijo: 'ts', comillas: "'''" },
  { sufijo: 'd', comillas: '"' },
  { sufijo: 's', comillas: "'" },
]

const PREFIJOS = [
  { clave: 'rf', regex: '(?:[rR][fF]|[fF][rR])', cruda: true, formateada: true },
  { clave: 'f', regex: '[fF]', cruda: false, formateada: true },
  { clave: 'r', regex: '(?:[rR][bB]?|[bB][rR])', cruda: true, formateada: false },
  { clave: 'n', regex: '[bBuU]?', cruda: false, formateada: false },
]

// Primero todas las triples: `""` + `"` no debe ganar a `"""`.
const CADENAS: Cadena[] = COMILLAS.flatMap(({ sufijo, comillas }) =>
  PREFIJOS.map((p) => ({
    nombre: `${p.clave}_${sufijo}`,
    apertura: p.regex + comillas,
    comillas,
    triple: comillas.length === 3,
    cruda: p.cruda,
    formateada: p.formateada,
  }))
)

function estadosDeCadena(c: Cadena): Record<string, Regla[]> {
  const comilla = c.comillas[0]
  const cierre = new RegExp(c.comillas)
  const escape = c.cruda ? 'string' : 'string.escape'
  // Una línea nueva termina las cadenas que no son de comillas triples.
  const finDeLinea: Regla[] = c.triple ? [] : [[/^/, { token: '', next: '@popall' }]]
  const interpolacion: Regla[] = c.formateada
    ? [
        [/\{\{|\}\}/, 'string.escape'],
        [/\{/, { token: 'interp', next: `@expr_${c.nombre}` }],
      ]
    : []
  const texto = c.formateada ? `[^\\\\${comilla}{}]+` : `[^\\\\${comilla}]+`

  const estados: Record<string, Regla[]> = {
    [`cad_${c.nombre}`]: [
      ...finDeLinea,
      [cierre, { token: 'string', next: '@pop' }],
      c.triple
        ? [/\\$/, escape]
        : [/\\$/, { token: escape, switchTo: `@sigue_${c.nombre}` }],
      // En una f-string, `\{` sigue abriendo la interpolación.
      [c.formateada ? /\\[^{}]/ : /\\./, escape],
      [/\\/, 'string'],
      ...interpolacion,
      [new RegExp(texto), 'string'],
      [/./, 'string'],
    ],
  }

  if (!c.triple) {
    // La línea que sigue a un `\` final: se consume algo antes de volver al
    // estado normal, para no disparar su regla de fin de línea.
    estados[`sigue_${c.nombre}`] = [
      [cierre, { token: 'string', next: '@pop' }],
      [/^\\$/, escape],
      [new RegExp(`^(?:${texto}|\\\\.|.)`), { token: 'string', switchTo: `@cad_${c.nombre}` }],
    ]
  }

  if (c.formateada) {
    const comentario: Regla[] = c.triple ? [[/#.*$/, 'comment']] : []
    estados[`expr_${c.nombre}`] = [
      ...finDeLinea,
      [/\}/, { token: 'interp', next: '@pop' }],
      // Conversión (`!r`), autodocumentado (`{x=}`) y formato (`:.2f`).
      [/![rsa](?=\s*[:}])/, 'interp'],
      [/=(?=\s*(?:[:}]|![rsa]))/, 'interp'],
      [/:/, { token: 'interp', switchTo: `@formato_${c.nombre}` }],
      [/[{[(]/, { token: '@brackets', next: `@anidada_${c.nombre}` }],
      ...comentario,
      { include: '@expresion' },
    ]
    // Dentro de paréntesis, corchetes o llaves, `:` y `}` ya no cierran nada de
    // la f-string: son de un corte, un diccionario o un conjunto.
    estados[`anidada_${c.nombre}`] = [
      ...finDeLinea,
      [/[{[(]/, { token: '@brackets', next: '@push' }],
      [/[}\])]/, { token: '@brackets', next: '@pop' }],
      [/:(?!=)/, 'delimiter'],
      ...comentario,
      { include: '@expresion' },
    ]
    estados[`formato_${c.nombre}`] = [
      ...finDeLinea,
      [/\}/, { token: 'interp', next: '@pop' }],
      [/\{/, { token: 'interp', next: `@expr_${c.nombre}` }],
      // La comilla de la f-string manda aunque falte la llave de cierre.
      [cierre, { token: '@rematch', next: '@pop' }],
      [/[^{}"']+/, 'interp'],
      [/./, 'interp'],
    ]
  }
  return estados
}

export const lenguajePython = {
  defaultToken: '',
  tokenPostfix: '.py',
  unicode: true,
  id: IDENTIFICADOR,
  control: CONTROL,
  operadores: OPERADORES_PALABRA,
  constantes: CONSTANTES,
  incorporadas: INCORPORADAS,
  brackets: [
    { open: '{', close: '}', token: 'delimiter.curly' },
    { open: '[', close: ']', token: 'delimiter.bracket' },
    { open: '(', close: ')', token: 'delimiter.parenthesis' },
  ],
  tokenizer: {
    root: [
      [/#.*$/, 'comment'],
      // Decorador: solo al empezar la línea; en medio, `@` es el producto de
      // matrices.
      [/^\s*@@@id(?:\.@id)*/, 'entity.function'],
      // `match`, `case` y `type` solo son palabras clave en su sentencia; como
      // nombres de variable siguen siendo nombres.
      [
        /^\s*(?:match|case)(?=\s+(?![=.,:;+*/%&|^<>!)\]])\S.*:(?:\s|#|$))/,
        'keyword',
      ],
      [/^\s*type(?=\s+@id\s*(?:\[[^\]]*\]\s*)?=(?!=))/, 'keyword'],
      // Lo que se asigna al empezar la línea es una variable del alumno, aunque
      // se llame `list` o `sum`.
      [/^\s*(?!self\b|cls\b)@id(?=\s*=(?!=))/, 'identifier'],
      { include: '@expresion' },
    ],
    // Lo que vale tanto en el código como dentro de `{...}` de una f-string.
    expresion: [
      ...CADENAS.map(
        (c): Regla => [new RegExp(c.apertura), { token: 'string', next: `@cad_${c.nombre}` }]
      ),
      [/(def)(\s+)(@id)/, ['keyword', 'white', 'entity.function']],
      [/(class)(\s+)(@id)/, ['keyword', 'white', 'entity.class']],
      // Atributos y métodos: `df.max` no es la función incorporada `max`.
      [/(\.)(@id)/, ['delimiter', 'identifier']],
      // Nombre de argumento (`key=len`), pegado al `=` como pide PEP 8.
      [
        /@id(?==(?!=))/,
        {
          cases: {
            'self|cls': 'variable.self',
            '@constantes': 'constant',
            '@control': 'keyword',
            '@default': 'identifier',
          },
        },
      ],
      [
        /@id/,
        {
          cases: {
            '@operadores': 'operator',
            '@constantes': 'constant',
            '@control': 'keyword',
            'self|cls': 'variable.self',
            '@incorporadas': 'support',
            '@default': 'identifier',
          },
        },
      ],
      [/0[xX](?:_?[\da-fA-F])+|0[bB](?:_?[01])+|0[oO](?:_?[0-7])+/, 'number'],
      [/(?:\d(?:_?\d)*(?:\.(?:\d(?:_?\d)*)?)?|\.\d(?:_?\d)*)(?:[eE][+-]?\d(?:_?\d)*)?[jJ]?/, 'number'],
      [/->|:=|\*\*=?|\/\/=?|<<=?|>>=?|[<>=!]=|[+\-*/%&|^@]=?|[<>=~]/, 'operator'],
      [/[{}[\]()]/, '@brackets'],
      [/[,:;.]/, 'delimiter'],
    ],
    ...Object.assign({}, ...CADENAS.map(estadosDeCadena)),
  },
} as unknown as languages.IMonarchLanguage

// Sangrado, autocierre y pares: los mismos de la contribución de Python de
// Monaco (MIT, Copyright (c) Microsoft Corporation), que al usar un id propio
// hay que declarar aquí.
export function configuracionPython(monaco: Monaco): languages.LanguageConfiguration {
  const pares = [
    { open: '{', close: '}' },
    { open: '[', close: ']' },
    { open: '(', close: ')' },
  ]
  return {
    comments: { lineComment: '#', blockComment: ["'''", "'''"] },
    brackets: [
      ['{', '}'],
      ['[', ']'],
      ['(', ')'],
    ],
    autoClosingPairs: [
      ...pares,
      { open: '"', close: '"', notIn: ['string'] },
      { open: "'", close: "'", notIn: ['string', 'comment'] },
    ],
    surroundingPairs: [...pares, { open: '"', close: '"' }, { open: "'", close: "'" }],
    onEnterRules: [
      {
        beforeText:
          /^\s*(?:def|class|for|if|elif|else|while|try|with|finally|except|async|match|case).*?:\s*$/,
        action: { indentAction: monaco.languages.IndentAction.Indent },
      },
    ],
    folding: {
      offSide: true,
      markers: { start: /^\s*#region\b/, end: /^\s*#endregion\b/ },
    },
  }
}
