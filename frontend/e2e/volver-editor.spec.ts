import { test, expect, type Page } from '@playwright/test'

/**
 * "Probar en el editor" es un enlace real (se abre en otra pestana) y el editor
 * sabe volver al ejemplo o al ejercicio del que se salio. Necesita el backend
 * local: usa la Referencia y las lecciones sembradas.
 */

async function api<T>(page: Page, ruta: string): Promise<T> {
  await page.goto('/dashboard')
  const token = await page.evaluate(() => localStorage.getItem('pycode_access_token'))
  const res = await page.request.get(`http://localhost:8000/api/v1${ruta}`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  expect(res.ok()).toBeTruthy()
  return (await res.json()) as T
}

const valorEditor = (page: Page) =>
  page.evaluate(() => {
    const w = window as unknown as {
      monaco?: { editor: { getModels(): { getValue(): string }[] } }
    }
    return w.monaco?.editor.getModels()[0]?.getValue().replace(/\r\n/g, '\n') ?? ''
  })

/** Sigue el enlace, comprueba el codigo, vuelve y mide que el destino se ve. */
async function idaYVuelta(page: Page, destino: string, volver: string) {
  const enlace = page.locator(`#${destino}`).getByRole('link', { name: 'Probar en el editor' })
  const codigo = (await page.locator(`#${destino} pre`).first().textContent())!.trimEnd()

  // Ctrl+clic: otra pestana, y esta no se mueve.
  const [otra] = await Promise.all([
    page.context().waitForEvent('page'),
    enlace.click({ modifiers: ['ControlOrMeta'] }),
  ])
  // La pestana nace en about:blank: leerla antes de que llegue falla.
  await otra.waitForURL(/\/editor\?/)
  await expect.poll(() => valorEditor(otra), { timeout: 30_000 }).toContain(codigo)
  await otra.close()
  await expect(enlace).toBeVisible()

  await enlace.click()
  await expect.poll(() => valorEditor(page), { timeout: 30_000 }).toContain(codigo)
  await page.reload()
  await expect.poll(() => valorEditor(page), { timeout: 30_000 }).toContain(codigo)
  await page.getByRole('link', { name: volver }).click()
  await expect(page.locator(`#${destino}`)).toBeInViewport()
}

test('desde un ejemplo de la Referencia se vuelve a ese ejemplo', async ({ page }) => {
  const indice = await api<{ tema: string }[]>(page, '/referencia')
  const tema = indice[0].tema
  const datos = await api<{ entradas: { slug: string; ejemplos: unknown[] }[] }>(
    page,
    `/referencia/${tema}`
  )
  const entrada = [...datos.entradas].sort((a, b) => b.ejemplos.length - a.ejemplos.length)[0]
  await page.goto(`/referencia/${tema}/${entrada.slug}`)
  await idaYVuelta(page, `ejemplo-${entrada.ejemplos.length - 1}`, 'Volver a la documentación')
})

test('desde un ejemplo de una leccion se vuelve a ese ejemplo', async ({ page }) => {
  const lecciones = await api<{ id: number; title: string }[]>(page, '/lessons')
  const leccion = lecciones.find((l) => l.title === 'Funciones y Parámetros')!
  await page.goto(`/lessons/${leccion.id}`)
  await expect(page.getByRole('link', { name: 'Probar en el editor' }).first()).toBeVisible()
  const total = await page.getByRole('link', { name: 'Probar en el editor' }).count()
  expect(total).toBeGreaterThan(2)
  await idaYVuelta(page, `ejemplo-${total - 1}`, 'Volver a la lección')
})

test('desde un ejercicio se vuelve a ese ejercicio', async ({ page }) => {
  const lecciones = await api<{ id: number; title: string }[]>(page, '/lessons')
  const leccion = lecciones.find((l) => l.title === 'Funciones y Parámetros')!
  await page.goto(`/lessons/${leccion.id}`)
  const tarjeta = page.locator('[id^="ejercicio-"]').last()
  const id = await tarjeta.getAttribute('id')
  await tarjeta.getByRole('link', { name: /Practicar en editor|Revisar/ }).first().click()
  await expect(page).toHaveURL(/\/editor\?lesson=/)
  await page.getByRole('link', { name: 'Volver a la lección' }).click()
  await expect(page.locator(`#${id}`)).toBeInViewport()
})
