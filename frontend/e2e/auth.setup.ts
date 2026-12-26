import { test as setup, expect } from '@playwright/test'

/**
 * Global setup que registra (idempotente) y logea un user E2E y guarda
 * el storageState en `e2e/.auth/user.json`. Los specs lo cargan via
 * `test.use({ storageState: ... })` para no quemar el rate limit de
 * /login (5/min) ni /register (3/hour) en cada test.
 */

const API_BASE = 'http://localhost:8000/api/v1'
export const E2E_USER = {
  email: 'e2e_runner@example.com',
  username: 'e2erunner',
  password: 'TestPass123',
}

const AUTH_FILE = 'e2e/.auth/user.json'

setup('authenticate E2E user once', async ({ page }) => {
  // Register (idempotente: 400 si ya existe, lo ignoramos)
  await page.request.post(`${API_BASE}/auth/register`, {
    data: E2E_USER,
    failOnStatusCode: false,
  })

  // Login UI -> obtiene tokens y los persiste en localStorage del browser
  await page.goto('/login', { waitUntil: 'domcontentloaded', timeout: 60_000 })
  await page.fill('input[type=email]', E2E_USER.email)
  await page.fill('input[type=password]', E2E_USER.password)
  await page.click('button[type=submit]')
  await page.waitForURL(/\/(dashboard|elige-ruta|$)/, { timeout: 15_000 })

  // Con ruta elegida, /dashboard y /lessons no redirigen a /elige-ruta. Se usa
  // "python" porque los demas specs trabajan con el Track 1.
  const token = await page.evaluate(() => localStorage.getItem('pycode_access_token'))
  const elegida = await page.request.put(`${API_BASE}/users/me/route`, {
    headers: { Authorization: `Bearer ${token}` },
    data: { route: 'python' },
  })
  expect(elegida.ok()).toBeTruthy()

  // Persiste cookies + localStorage al archivo
  await page.context().storageState({ path: AUTH_FILE })
})
