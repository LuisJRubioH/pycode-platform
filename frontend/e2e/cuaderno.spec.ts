import { test, expect, type Page } from '@playwright/test'

/** Cuaderno de punta a punta, con Pyodide real. */

const celda = (page: Page, nombre: string) => page.getByRole('region', { name: nombre, exact: true })

async function escribir(page: Page, nombre: string, codigo: string) {
  const c = celda(page, nombre)
  await c.locator('.monaco-editor').first().click()
  await page.keyboard.press('Control+A')
  await page.keyboard.insertText(codigo)
}

test('ejecuta celdas, comparte variables y muestra valores, graficas y errores', async ({ page }) => {
  test.setTimeout(150_000)
  await page.goto('/cuadernos/optimizadores')
  await expect(page.getByRole('heading', { name: /Optimizadores/ })).toBeVisible()
  // Las formulas se dibujan: no quedan signos de dolar sueltos.
  await expect(page.locator('math').first()).toBeVisible()
  await expect(page.locator('.katex-error')).toHaveCount(0)
  await expect(page.locator('main, body').first()).not.toContainText('$$')

  await page.getByRole('button', { name: 'Ejecutar Código 1' }).click()
  await expect(celda(page, 'Código 1').getByAltText('Gráfica 1 de la celda')).toBeVisible({
    timeout: 90_000,
  })

  // Sin completar, la celda siguiente dice que hacer.
  await page.getByRole('button', { name: 'Ejecutar Código 2' }).click()
  await expect(celda(page, 'Código 2')).toContainText('[2]')
  await page.getByRole('button', { name: 'Ejecutar Código 3' }).click()
  await expect(celda(page, 'Código 3')).toContainText('Primero completa la función paso_gd')
  await expect(celda(page, 'Código 3')).not.toContainText('_pyodide')

  // Mayus+Enter ejecuta la celda que se esta editando, y no otra.
  await escribir(
    page,
    'Código 2',
    // En una linea: Monaco sangra lo que se inserta en varias.
    'paso_gd = lambda w, g, tasa: w - tasa * g\npaso_gd(np.array([1.0, 2.0]), np.array([10.0, -10.0]), 0.1)',
  )
  await page.keyboard.press('Shift+Enter')
  await expect(celda(page, 'Código 2')).toContainText('array([0., 3.])')
  await page.getByRole('button', { name: 'Ejecutar Código 3' }).click()
  await expect(celda(page, 'Código 3')).toContainText('Pérdida tras 40 pasos: 0.13212')

  // Una celda propia: agregar, tabla de pandas, borrar y deshacer.
  await page.getByRole('button', { name: 'Agregar código debajo de Código 3' }).click()
  await escribir(page, 'Código 4', 'import pandas as pd\npd.DataFrame({"a": [1, 2]})')
  await page.getByRole('button', { name: 'Ejecutar Código 4' }).click()
  await expect(celda(page, 'Código 4').getByRole('table')).toBeVisible({ timeout: 60_000 })
  await page.getByRole('button', { name: 'Borrar Código 4' }).click()
  await expect(page.getByRole('table')).toHaveCount(0)
  await page.getByRole('button', { name: 'Deshacer' }).click()
  await expect(celda(page, 'Código 4')).toContainText('DataFrame')
})

test('detener un bucle infinito conserva el codigo y avisa de las variables', async ({ page }) => {
  test.setTimeout(120_000)
  await page.goto('/cuadernos/optimizadores')
  await escribir(page, 'Código 2', 'x = 1\nx')
  await page.keyboard.press('Shift+Enter')
  await expect(celda(page, 'Código 2')).toContainText('[1]', { timeout: 90_000 })
  await escribir(page, 'Código 2', 'while True: pass')
  await page.keyboard.press('Shift+Enter')
  await expect(page.getByText('Ejecutando...')).toBeVisible()
  await page.getByRole('button', { name: 'Detener' }).click()
  await expect(page.getByText(/Las variables se borraron/)).toBeVisible()
  await expect(celda(page, 'Código 2')).toContainText('while True')
  await escribir(page, 'Código 2', '1 + 1')
  await page.keyboard.press('Shift+Enter')
  await expect(celda(page, 'Código 2')).toContainText('[1]', { timeout: 60_000 })
})

test('detener mientras se prepara Python no deja la pagina bloqueada', async ({ page }) => {
  await page.route('**/pyodide.asm.wasm', () => {}) // no responde nunca
  await page.goto('/cuadernos/optimizadores')
  await page.getByRole('button', { name: 'Ejecutar todo' }).click()
  await expect(page.getByText(/Preparando Python/)).toBeVisible()
  await page.getByRole('button', { name: 'Detener' }).click()
  await expect(page.getByRole('button', { name: 'Ejecutar todo' })).toBeEnabled()
})
