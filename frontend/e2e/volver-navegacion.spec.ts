import { test, expect, type Page } from '@playwright/test'

/**
 * Desde cualquier lista o panel que lleva a practicar se puede volver al punto
 * de partida, o abrir en otra pestana sin perder la sesion. Necesita backend.
 */

async function nuevaPestana(page: Page, pulsar: () => Promise<void>) {
  const [otra] = await Promise.all([page.context().waitForEvent('page'), pulsar()])
  await otra.waitForURL(/\/(editor|tutor|lessons)/)
  // La sesion viaja: no aparece "Iniciar Sesion".
  await expect(otra.getByRole('navigation').first()).toContainText('Salir')
  await otra.close()
}

test('puzzle: al tutor y de vuelta al mismo puzzle', async ({ page }) => {
  await page.goto('/puzzles')
  const lista = page.getByRole('button', { name: /ELO \d/ })
  await lista.nth(2).click()
  const titulo = (await lista.nth(2).innerText()).split('\n')[0]
  const enlace = page.getByRole('link', { name: /tutor/i }).last()
  await nuevaPestana(page, () => enlace.click({ modifiers: ['ControlOrMeta'] }))
  await enlace.click()
  // Se ve sin desplazar la pagina.
  await expect(page.getByRole('link', { name: 'Volver al puzzle' })).toBeInViewport()
  await page.getByRole('link', { name: 'Volver al puzzle' }).click()
  await expect(page).toHaveURL(/\/puzzles\?puzzle=\d+/)
  await expect(page.getByRole('heading', { name: titulo })).toBeVisible()
})

test('entrevista: al tutor y de vuelta al mismo problema', async ({ page }) => {
  await page.goto('/interview')
  const lista = page.getByRole('button', { name: /ELO \d/ })
  await lista.nth(1).click()
  const titulo = (await lista.nth(1).innerText()).split('\n')[0]
  await page.getByRole('link', { name: /tutor/i }).last().click()
  await page.getByRole('link', { name: 'Volver al problema' }).click()
  await expect(page.getByRole('heading', { name: titulo })).toBeVisible()
})

test('reto: al editor y de vuelta al mismo reto', async ({ page }) => {
  // Se entra con el filtro puesto y se elige un reto que no es el primero.
  await page.goto('/challenges?dificultad=medium')
  const enlace = page.getByRole('link', { name: /Resolver en el editor/ })
  await expect(enlace).toBeVisible()
  const primero = (await enlace.getAttribute('href'))!
  await page.locator('main .space-y-3 > button').nth(3).click()
  await expect(enlace).not.toHaveAttribute('href', primero)
  const antes = await enlace.getAttribute('href')
  await nuevaPestana(page, () => enlace.click({ modifiers: ['ControlOrMeta'] }))
  await enlace.click()
  await page.getByRole('link', { name: 'Volver a retos' }).click()
  await expect(page).toHaveURL(/\/challenges\?reto=\d+&dificultad=medium/)
  await expect(page.getByRole('link', { name: /Resolver en el editor/ })).toHaveAttribute(
    'href',
    antes!
  )
})

test('competencias: leccion, ejercicio y de vuelta hasta la competencia', async ({ page }) => {
  await page.goto('/competencias')
  const tarjeta = page.locator('#competencia-funciones')
  await tarjeta.getByRole('link').first().click()
  await expect(page.getByRole('link', { name: 'Volver a Competencias' })).toBeVisible()
  await page.getByRole('link', { name: /Practicar en editor|Revisar$/ }).first().click()
  await page.getByRole('link', { name: 'Volver a la lección' }).click()
  await page.getByRole('link', { name: 'Revisar con tutor' }).first().click()
  await page.getByRole('link', { name: 'Volver a la lección' }).click()
  await page.getByRole('link', { name: 'Volver a Competencias' }).click()
  await expect(tarjeta).toBeInViewport()
})

test('dashboard: editor, tutor y lecciones vuelven al Dashboard', async ({ page }) => {
  for (const nombre of ['Abrir Editor', 'Tutor IA', 'Continuar Lección']) {
    await page.goto('/dashboard')
    await page.getByRole('main').getByRole('link', { name: nombre }).click()
    await page.getByRole('link', { name: 'Volver al Dashboard' }).click()
    await expect(page).toHaveURL(/\/dashboard$/)
  }
})
