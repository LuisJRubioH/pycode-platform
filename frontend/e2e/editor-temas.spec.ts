import { test, expect, type Page } from '@playwright/test'

/**
 * El resaltador y los temas en el editor real (Monaco del CDN, no el doble de
 * vitest): cada categoria sale con su color, en una carga en frio y al volver
 * al editor, y el sangrado y el autocierre de Python siguen funcionando.
 */

const CODIGO = `# promedio
def media(notas):
    if True and notas:
        print("total", 42)
        print(f"{notas}")
`

// Colores de One Dark y Dracula tal como los calcula el navegador.
const ONE_DARK = {
  '# promedio': 'rgb(143, 147, 156)',
  def: 'rgb(198, 120, 221)',
  media: 'rgb(97, 175, 239)',
  if: 'rgb(198, 120, 221)',
  True: 'rgb(209, 154, 102)',
  and: 'rgb(225, 112, 121)',
  print: 'rgb(86, 182, 194)',
  '"total"': 'rgb(152, 195, 121)',
  '42': 'rgb(209, 154, 102)',
  // La llave de la f-string, sin el color por nivel de Monaco.
  '{': 'rgb(206, 124, 116)',
  notas: 'rgb(171, 178, 191)',
}
const DRACULA = {
  '# promedio': 'rgb(131, 144, 183)',
  if: 'rgb(255, 121, 198)',
  True: 'rgb(189, 147, 249)',
  print: 'rgb(139, 233, 253)',
  media: 'rgb(80, 250, 123)',
  '"total"': 'rgb(241, 250, 140)',
  '42': 'rgb(255, 184, 108)',
  '{': 'rgb(255, 121, 198)',
}

interface ModeloMonaco {
  getValue(): string
  setValue(v: string): void
  getLanguageId(): string
}
type VentanaConMonaco = Window & { monaco: { editor: { getModels(): ModeloMonaco[] } } }

async function escribirModelo(page: Page, codigo: string) {
  await expect(page.locator('.monaco-editor .view-lines')).toBeVisible({ timeout: 30_000 })
  await page.evaluate((v) => {
    const { monaco } = window as unknown as VentanaConMonaco
    monaco.editor.getModels()[0].setValue(v)
  }, codigo)
}

// Color con el que se pinta cada trozo (el primer `span` cuyo texto coincide).
async function colores(page: Page, textos: string[]) {
  return page.evaluate((buscados) => {
    const spans = Array.from(document.querySelectorAll('.monaco-editor .view-line span span'))
    return Object.fromEntries(
      buscados.map((texto) => {
        // Monaco pinta los espacios como no separables y puede pegarlos al trozo.
        const span = spans.find((s) => s.textContent?.replace(/\u00a0/g, ' ').trim() === texto)
        return [texto, span ? getComputedStyle(span).color : 'no encontrado']
      })
    )
  }, textos)
}

const esperarColores = (page: Page, esperados: Record<string, string>) =>
  expect.poll(() => colores(page, Object.keys(esperados))).toEqual(esperados)

// Sin tema elegido el editor acompana al modo: estos casos miden One Dark.
test.use({ colorScheme: 'dark' })

test.describe('en modo claro', () => {
  test.use({ colorScheme: 'light' })

  test('sin tema elegido el editor usa Claro', async ({ page }) => {
    await page.goto('/editor')
    await escribirModelo(page, CODIGO)
    await esperarColores(page, { def: 'rgb(0, 0, 255)', '# promedio': 'rgb(0, 128, 0)' })
  })
})

test('cada categoria tiene su color, en frio y al volver al editor', async ({ page }) => {
  await page.goto('/editor')
  await escribirModelo(page, CODIGO)
  await esperarColores(page, ONE_DARK)
  expect(
    await page.evaluate(() =>
      (window as unknown as VentanaConMonaco).monaco.editor.getModels()[0].getLanguageId()
    )
  ).toBe('python-pycode')

  // Ir a otra pagina y volver sin recargar: Monaco ya esta en memoria.
  await page.locator('a[href="/dashboard"]').first().click()
  await expect(page.locator('.monaco-editor')).toHaveCount(0)
  await page.locator('a[href="/editor"]').first().click()
  await escribirModelo(page, CODIGO)
  await esperarColores(page, ONE_DARK)
})

test('el tema elegido se aplica y sobrevive a la recarga', async ({ page }) => {
  await page.goto('/editor')
  await escribirModelo(page, CODIGO)
  await page.getByTitle('Configuracion').click()
  await page.getByLabel('Tema').selectOption({ label: 'Dracula' })
  await esperarColores(page, DRACULA)

  await page.reload()
  await escribirModelo(page, CODIGO)
  await esperarColores(page, DRACULA)
})

test('Enter tras `def f():` sangra, y parentesis y comillas se cierran solos', async ({ page }) => {
  await page.goto('/editor')
  await escribirModelo(page, '')
  await page.locator('.monaco-editor .view-lines').click()
  // Con pausa entre teclas, como una persona: sin ella Playwright adelanta al
  // autocierre (tambien con el `python` de Monaco). El `)` tecleado salta por
  // encima del que se cerro solo.
  await page.keyboard.type('def f():', { delay: 60 })
  await page.keyboard.press('Enter')
  await page.keyboard.type('print("a', { delay: 60 })
  await expect
    .poll(() =>
      page.evaluate(() =>
        (window as unknown as VentanaConMonaco).monaco.editor
          .getModels()[0]
          .getValue()
          .replace(/\r\n/g, '\n')
      )
    )
    .toBe('def f():\n    print("a")')
})
