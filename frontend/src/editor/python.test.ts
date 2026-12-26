// El resaltador se prueba con el motor Monarch real de `monaco-editor`, no con
// una imitacion: compila las reglas y tokeniza linea a linea como el editor.
import { describe, expect, it } from 'vitest'
// @ts-expect-error modulo interno de Monaco, sin tipos
import { compile } from 'monaco-editor/esm/vs/editor/standalone/common/monarch/monarchCompile.js'
// @ts-expect-error modulo interno de Monaco, sin tipos
import { MonarchTokenizer } from 'monaco-editor/esm/vs/editor/standalone/common/monarch/monarchLexer.js'
import { PYTHON_ID, lenguajePython } from './python'

const motor = new MonarchTokenizer(
  { isRegisteredLanguageId: () => true, getLanguageIdByMimeType: () => null },
  {},
  PYTHON_ID,
  compile(PYTHON_ID, lenguajePython),
  {
    getValue: () => 20000,
    onDidChangeConfiguration: () => ({ dispose: () => {} }),
  }
)

type Trozo = [string, string]

// Trozos [texto, categoria] sin los blancos, juntando los vecinos iguales.
function tokenizar(codigo: string): Trozo[] {
  let estado = motor.getInitialState()
  const salida: Trozo[] = []
  for (const linea of codigo.split('\n')) {
    const r = motor.tokenize(linea, true, estado)
    estado = r.endState
    r.tokens.forEach((t: { offset: number; type: string }, i: number) => {
      const fin = r.tokens[i + 1]?.offset ?? linea.length
      const texto = linea.slice(t.offset, fin).trim()
      if (texto) salida.push([texto, t.type.replace(/\.py$/, '')])
    })
  }
  return salida
}

// La categoria con la que sale la n-esima aparicion de un trozo.
function categoria(codigo: string, texto: string, n = 0): string {
  const hallados = tokenizar(codigo).filter(([t]) => t === texto)
  expect(hallados.length, `"${texto}" en ${JSON.stringify(tokenizar(codigo))}`).toBeGreaterThan(n)
  return hallados[n][1]
}

describe('resaltador de Python', () => {
  it('separa control, operadores, constantes, incorporadas y numeros', () => {
    const c = 'if x is not None and True:\n    print(len(x) + 2)'
    expect(categoria(c, 'if')).toBe('keyword')
    for (const op of ['is', 'not', 'and', '+']) expect(categoria(c, op)).toBe('operator')
    expect(categoria(c, 'None')).toBe('constant')
    expect(categoria(c, 'True')).toBe('constant')
    expect(categoria(c, 'print')).toBe('support')
    expect(categoria(c, 'len')).toBe('support')
    expect(categoria(c, '2')).toBe('number')
  })

  it('marca los nombres de def y class, async def, decoradores y self', () => {
    const c = 'class Nota:\n    @property\n    async def media(self, otra):\n        return a @ b'
    expect(categoria(c, 'Nota')).toBe('entity.class')
    expect(categoria(c, '@property')).toBe('entity.function')
    expect(categoria(c, 'async')).toBe('keyword')
    expect(categoria(c, 'def')).toBe('keyword')
    expect(categoria(c, 'media')).toBe('entity.function')
    expect(categoria(c, 'self')).toBe('variable.self')
    expect(categoria(c, '@')).toBe('operator')
  })

  it.each(['1_000', '1e-3', '.5', '5.', '0xFF_FF', '0b10', '0o17', '2.5E+10', '3j'])(
    'reconoce el numero %s',
    (n) => {
      expect(categoria(`x = ${n}`, n)).toBe('number')
    }
  )

  it('no pinta como incorporada un atributo, un argumento ni una variable', () => {
    expect(categoria('df.max()', 'max')).toBe('identifier')
    expect(categoria('sorted(v, key=len)', 'key')).toBe('identifier')
    expect(categoria('sorted(v, key=len)', 'len')).toBe('support')
    expect(categoria('dict(id=1)', 'id')).toBe('identifier')
    expect(categoria('    list = []', 'list')).toBe('identifier')
    expect(categoria('def f(a: int = 0):', 'int')).toBe('support')
  })

  it('no parte los nombres con tildes o enie', () => {
    const c = 'año_in = número + mínimo'
    expect(categoria(c, 'año_in')).toBe('identifier')
    expect(categoria(c, 'número')).toBe('identifier')
    expect(categoria(c, 'mínimo')).toBe('identifier')
  })

  it('match, case y type son palabras clave solo en su sentencia', () => {
    const c = 'match orden:\n    case [x, y] if x:\n        pass\n    case -1:\n        pass'
    expect(categoria(c, 'match')).toBe('keyword')
    expect(categoria(c, 'case')).toBe('keyword')
    expect(categoria(c, 'case', 1)).toBe('keyword')
    expect(categoria('type Vector = list[float]', 'type')).toBe('keyword')
    expect(categoria('match = re.match(p, s)', 'match')).toBe('identifier')
    expect(categoria('print(case)', 'case')).toBe('identifier')
    expect(categoria('type(x)', 'type')).toBe('support')
  })

  it.each(['r', 'R', 'b', 'B', 'u', 'U', 'rb', 'Rb', 'BR', 'f', 'F', 'rf', 'fR', 'FR'])(
    'el prefijo %s forma parte de la cadena',
    (prefijo) => {
      for (const q of ['"', "'", '"""', "'''"]) {
        const c = `x = ${prefijo}${q}hola${q} + 1`
        expect(categoria(c, `${prefijo}${q}hola${q}`), c).toBe('string')
        expect(categoria(c, '1'), c).toBe('number')
      }
    }
  )

  it('distingue los escapes, tambien en cadenas triples, y no en las crudas', () => {
    for (const q of ['"', "'", '"""', "'''"]) {
      expect(categoria(`${q}a\\nb${q}`, '\\n')).toBe('string.escape')
      expect(tokenizar(`r${q}a\\nb${q}`)).toEqual([[`r${q}a\\nb${q}`, 'string']])
    }
    expect(categoria('"""dice \\""" y sigue""" + 1', '1')).toBe('number')
  })

  it.each(['"', "'", '"""', "'''"])('f-string con %s: llaves, expresion y formato', (q) => {
    const c = `f${q}{{a}} {len(x)!r:>{ancho}.2f} fin${q} + 1`
    expect(categoria(c, '{{')).toBe('string.escape')
    expect(categoria(c, '{')).toBe('interp')
    expect(categoria(c, 'len')).toBe('support')
    expect(categoria(c, 'x')).toBe('identifier')
    expect(categoria(c, '!r:>{')).toBe('interp')
    expect(categoria(c, 'ancho')).toBe('identifier')
    expect(categoria(c, `fin${q}`)).toBe('string')
    expect(categoria(c, '1')).toBe('number')
  })

  it('admite llaves, corchetes y comillas anidadas dentro de la interpolacion', () => {
    const c = `f"{d['a'][1:2]} {d["b"]} { {k: v for k in x} } {a != b} {n=}" + 1`
    expect(categoria(c, "'a'")).toBe('string')
    expect(categoria(c, '"b"')).toBe('string')
    expect(categoria(c, 'for')).toBe('keyword')
    expect(categoria(c, '!=')).toBe('operator')
    expect(categoria(c, '1', 1)).toBe('number')
    expect(categoria(c, '+')).toBe('operator')
  })

  it('una f-string triple sigue en las lineas siguientes', () => {
    const c = `f'''\nTotal: {sum(v)}\n{\n  max(v)  # tope\n}\n''' + 1`
    expect(categoria(c, 'Total:')).toBe('string')
    expect(categoria(c, 'sum')).toBe('support')
    expect(categoria(c, 'max')).toBe('support')
    expect(categoria(c, '# tope')).toBe('comment')
    expect(categoria(c, '1')).toBe('number')
  })

  it.each([
    'x = "sin cerrar',
    "x = 'sin cerrar",
    'x = r"sin cerrar \\',
    'x = "termina en escape \\n',
    'x = f"abierta {',
    'x = f"abierta {total',
    'x = f"abierta {total:.2f',
    'x = f"sin llave {x"',
    'x = f"formato {x:.2f"',
    'x = f"{d[',
    'x = f"{{',
  ])('%s no contamina la linea siguiente', (abierta) => {
    // Con `\` final hay una linea de continuacion antes de volver al codigo.
    const extra = abierta.endsWith('\\') ? 'fin"\n' : ''
    const c = `${abierta}\n${extra}if True: pass`
    expect(categoria(c, 'if')).toBe('keyword')
    expect(categoria(c, 'True')).toBe('constant')
  })

  it('una cadena partida con \\ continua en la linea siguiente y ahi termina', () => {
    const c = 'x = "uno \\\ndos" + 1\nif x: pass'
    expect(categoria(c, 'dos"')).toBe('string')
    expect(categoria(c, '1')).toBe('number')
    expect(categoria(c, 'if')).toBe('keyword')
  })
})
