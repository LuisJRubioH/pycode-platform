import { test, expect, type Page } from '@playwright/test'

/** Tema NumPy de la Documentacion, con Pyodide real. */

async function escribir(page: Page, codigo: string) {
  await page.locator('.monaco-editor').first().click()
  await page.keyboard.press('Control+A')
  await page.keyboard.insertText(codigo)
}

test('un ejemplo de np.linalg.solve corre en el editor', async ({ page }) => {
  test.setTimeout(120_000)
  await page.goto('/referencia')
  await page.getByRole('button', { name: 'NumPy' }).click()
  await page.getByRole('button', { name: /resolver e invertir/ }).click()
  await page.getByRole('link', { name: /solve/ }).first().click()
  const salida = (await page.locator('#ejemplo-0 pre').last().textContent())!.trim()

  await page.locator('#ejemplo-0').getByRole('link', { name: 'Probar en el editor' }).click()
  await page.getByRole('button', { name: /^Ejecutar$/ }).click()

  await expect(page.getByText(salida.split('\n')[0]).last()).toBeVisible({ timeout: 90_000 })
})

test('un ejercicio falla con el codigo inicial y pasa con la solucion', async ({ page }) => {
  test.setTimeout(120_000)
  await page.goto('/referencia/numpy/ejercicio-tabla-de-multiplicar-como-arreglo')
  const comprobar = page.getByRole('button', { name: 'Comprobar' })

  await comprobar.click()
  await expect(page.getByText(/NoneType.*shape/)).toBeVisible({ timeout: 90_000 })

  // Un error dentro de su funcion lleva el numero de linea de su codigo.
  await escribir(page, 'tabla = lambda n: nada')
  await comprobar.click()
  await expect(page.getByText(/NameError.*\(línea 1 de tu código\)/)).toBeVisible()

  // Casi bien: dice que comprobacion no se cumple.
  await escribir(page, 'import numpy as np; tabla = lambda n: np.ones((n, n), int)')
  await comprobar.click()
  await expect(page.getByText(/No se cumple: tabla\(3\)\.tolist\(\)/)).toBeVisible()

  await page.getByRole('button', { name: 'Ver solución' }).click()
  await expect(page.getByRole('region', { name: 'Solución', exact: true })).toContainText('np.arange')
  await escribir(
    page,
    'import numpy as np; tabla = lambda n: np.arange(1, n + 1)[:, None] * np.arange(1, n + 1)',
  )
  await comprobar.click()
  await expect(page.getByText('Correcto', { exact: true })).toBeVisible()
})
