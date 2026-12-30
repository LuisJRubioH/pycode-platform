import { test, expect, type Page } from '@playwright/test'

/**
 * Contraste medido en el navegador de las paginas que estaban fijas en claro,
 * en los dos modos, y que en oscuro no quede ningun panel blanco.
 */

const RUTAS = ['/challenges', '/puzzles', '/interview', '/tutor', '/competencias',
  '/capstones/track-1-cli-ventas', '/verify/no-existe']

function medir(page: Page, oscuro: boolean) {
  return page.evaluate((oscuro) => {
    const rgba = (c: string) => {
      const n = c.match(/[\d.]+/g)!.map(Number)
      // `color-mix` se calcula como `color(srgb 0..1)`.
      const k = c.startsWith('color(') ? 255 : 1
      return { r: n[0] * k, g: n[1] * k, b: n[2] * k, a: n[3] ?? 1 }
    }
    const lum = (c: { r: number; g: number; b: number }) => {
      const f = (v: number) => (v / 255 <= 0.03928 ? v / 3294.6 : ((v / 255 + 0.055) / 1.055) ** 2.4)
      return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b)
    }
    const fondoDe = (el: Element | null) => {
      for (; el; el = el.parentElement) {
        const c = rgba(getComputedStyle(el).backgroundColor)
        if (c.a > 0.5) return c
      }
      return rgba(getComputedStyle(document.body).backgroundColor)
    }
    const fallos: string[] = []
    for (const el of Array.from(document.querySelectorAll<HTMLElement>('main *'))) {
      const caja = el.getBoundingClientRect()
      if (!caja.width || !caja.height) continue
      const nombre = `${el.tagName} "${(el.textContent ?? '').trim().slice(0, 30)}" [${el.getAttribute('class') ?? ''}]`
      const propio = rgba(getComputedStyle(el).backgroundColor)
      if (oscuro && propio.a > 0.5 && caja.width * caja.height > 2000 && lum(propio) > 0.8) {
        fallos.push(`panel claro: ${nombre}`)
      }
      const texto = Array.from(el.childNodes).some((n) => n.nodeType === 3 && n.textContent!.trim())
      // Los controles deshabilitados quedan fuera de WCAG 1.4.3.
      if (!texto || el.closest(':disabled')) continue
      const e = getComputedStyle(el)
      const a = lum(rgba(e.color))
      const b = lum(fondoDe(el))
      const contraste = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)
      const grande = parseFloat(e.fontSize) >= 24 || (parseFloat(e.fontSize) >= 18.66 && +e.fontWeight >= 700)
      if (contraste < (grande ? 3 : 4.5)) fallos.push(`${contraste.toFixed(2)}: ${nombre}`)
    }
    // El placeholder es un pseudoelemento: se mide aparte.
    for (const el of Array.from(document.querySelectorAll('main [placeholder]'))) {
      const a = lum(rgba(getComputedStyle(el, '::placeholder').color))
      const b = lum(fondoDe(el))
      const contraste = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)
      if (contraste < 4.5) fallos.push(`${contraste.toFixed(2)}: placeholder ${el.getAttribute('placeholder')}`)
    }
    return [...new Set(fallos)]
  }, oscuro)
}

for (const modo of ['light', 'dark'] as const) {
  test(`contraste en las paginas convertidas (${modo})`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: modo })
    const fallos: string[] = []
    for (const ruta of RUTAS) {
      await page.goto(ruta)
      await page.waitForLoadState('networkidle')
      await page.waitForTimeout(800)
      fallos.push(...(await medir(page, modo === 'dark')).slice(0, 12).map((f) => `${ruta} ${f}`))
    }
    expect(fallos).toEqual([])
  })
}

for (const modo of ['light', 'dark'] as const) {
  test(`contraste del resultado de un puzzle y su historial (${modo})`, async ({ page }) => {
    await page.emulateMedia({ colorScheme: modo })
    await page.goto('/puzzles')
    await page.getByRole('textbox').fill('respuesta equivocada')
    await page.getByRole('button', { name: 'Evaluar respuesta' }).click()
    await page.waitForTimeout(1500)
    expect(await medir(page, modo === 'dark')).toEqual([])

    // El foco entra en el dialogo, no sale con Tab y al cerrar vuelve a la respuesta.
    const dialogo = page.getByRole('dialog')
    await expect(dialogo.locator(':focus')).toHaveCount(1)
    for (let i = 0; i < 4; i++) {
      await page.keyboard.press('Tab')
      await expect(dialogo.locator(':focus')).toHaveCount(1)
    }
    await page.keyboard.press('Escape')
    await expect(page.getByRole('textbox')).toBeFocused()
  })
}


test('una respuesta muy larga en el historial no ensancha la pagina', async ({ page }) => {
  const intento = { id: 1, correct: false, user_answer: 'x'.repeat(400), created_at: '2026-01-01T00:00:00Z' }
  await page.route('**/api/v1/elo/puzzles/*/attempts**', (route) =>
    route.fulfill({ json: { items: [intento] } })
  )
  await page.goto('/puzzles')
  await page.getByRole('button', { name: /intentos previos/i }).click()
  const sobra = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth
  )
  expect(sobra).toBeLessThanOrEqual(1)
})

for (const modo of ['light', 'dark'] as const) {
  test(`contraste de las pistas y de ver solucion (${modo})`, async ({ page }) => {
    const puzzle = { id: 1, title: 'Suma', category: 'python', topic: 'lists', code_snippet: 'print([4, 9])',
      difficulty_label: 'Easy', elo_rating: 1000, solve_rate: 50, attempted: false, solved: false, revealed: false }
    await page.route('**/api/v1/elo/puzzles?**', (r) => r.fulfill({ json: { items: [puzzle], total: 1 } }))
    await page.route('**/api/v1/elo/puzzles/1/attempts**', (r) => r.fulfill({ json: { items: [] } }))
    await page.route('**/api/v1/elo/puzzles/1/solution', (r) =>
      r.fulfill({ json: { correct_output: '[4, 9]', explanation: 'Imprime la lista.', elo_delta_user: -16, user_elo_after: 984 } })
    )
    await page.route('**/api/v1/elo/attempt', (r) =>
      r.fulfill({ json: { correct: false, correct_output: null, explanation: null, mismatch: 'No coincide.',
        hints: ['Mira los corchetes.'], revealed: false, attempts_left: 2, counted: false, user_elo_before: 1000,
        user_elo_after: 1000, elo_delta_user: 0, puzzle_elo_before: 1000, puzzle_elo_after: 1000,
        rank_before: 'Beginner', rank_after: 'Beginner', rank_changed: false, rank_color: '#94A3B8',
        expected_probability: 0.5, win_probability_label: 'Pareja' } })
    )
    await page.emulateMedia({ colorScheme: modo })
    await page.goto('/puzzles')
    await page.getByRole('textbox').fill('[4]')
    await page.getByRole('button', { name: 'Evaluar respuesta' }).click()
    await page.getByRole('button', { name: 'Ver una pista' }).click()
    await page.waitForTimeout(800)
    expect(await medir(page, modo === 'dark')).toEqual([])
    await page.keyboard.press('Escape')

    await page.getByRole('button', { name: 'Ver solución' }).click()
    expect(await medir(page, modo === 'dark')).toEqual([])
    await page.getByRole('button', { name: 'Sí, mostrar' }).click()
    await expect(page.getByText('Imprime la lista.')).toBeVisible()
    expect(await medir(page, modo === 'dark')).toEqual([])
  })
}
