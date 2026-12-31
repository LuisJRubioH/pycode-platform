import { expect, test } from '@playwright/test'

// La API va simulada: el comportamiento del servidor lo cubren sus pruebas.
const puzzle = {
  id: 1,
  title: 'Suma de listas',
  category: 'python',
  topic: 'lists',
  code_snippet: 'print([4, 9])',
  difficulty_label: 'Easy',
  elo_rating: 1000,
  solve_rate: 50,
  attempted: false,
  solved: false,
  revealed: false,
}
const fallo = {
  correct: false,
  correct_output: null,
  explanation: null,
  mismatch: 'El elemento 2 no coincide.',
  hints: ['Mira los corchetes.', 'Recorre la lista en orden.'],
  revealed: false,
  attempts_left: 2,
  counted: true,
  user_elo_before: 1000,
  user_elo_after: 984,
  elo_delta_user: -16,
  puzzle_elo_before: 1000,
  puzzle_elo_after: 1016,
  rank_before: 'Beginner',
  rank_after: 'Basic Knowledge',
  rank_changed: false,
  rank_color: '#94A3B8',
  expected_probability: 0.5,
  win_probability_label: 'Pareja',
}

test.beforeEach(async ({ page }) => {
  await page.route('**/api/v1/elo/puzzles?**', (r) => r.fulfill({ json: { items: [puzzle], total: 1 } }))
  await page.route('**/api/v1/elo/puzzles/1/attempts**', (r) => r.fulfill({ json: { items: [], total: 0 } }))
  await page.route('**/api/v1/elo/puzzles/1/solution', (r) =>
    r.fulfill({
      json: { correct_output: '[4, 9]', explanation: 'Imprime la lista.', elo_delta_user: 0, user_elo_after: 984 },
    })
  )
  await page.route('**/api/v1/elo/attempt', (r) => r.fulfill({ json: fallo }))
  await page.goto('/puzzles')
})

test('al fallar no muestra la solucion y ofrece pistas e intentar de nuevo', async ({ page }) => {
  await page.getByRole('textbox').fill('[4, 8]')
  await page.getByRole('button', { name: 'Evaluar respuesta' }).click()
  const dialogo = page.getByRole('dialog')
  await expect(dialogo).toContainText('El elemento 2 no coincide.')
  await expect(dialogo).not.toContainText('[4, 9]')
  await dialogo.getByRole('button', { name: 'Ver una pista' }).click()
  await expect(dialogo).toContainText('Pista 1: Mira los corchetes.')
  await expect(dialogo).not.toContainText('Recorre la lista')
  await dialogo.getByRole('button', { name: 'Ver otra pista' }).click()
  await expect(dialogo).toContainText('Pista 2: Recorre la lista en orden.')
  await dialogo.getByRole('button', { name: 'Intentar de nuevo' }).click()
  await expect(dialogo).toBeHidden()
  await expect(page.getByRole('textbox')).toHaveValue('[4, 8]')

  // Las pistas pedidas siguen a la vista al corregir y en el siguiente fallo.
  await expect(page.getByText('Recorre la lista en orden.')).toBeVisible()
  await page.getByRole('button', { name: 'Evaluar respuesta' }).click()
  await expect(dialogo).toContainText('Pista 2: Recorre la lista en orden.')
})

test('bajar de rango no se anuncia como premio', async ({ page }) => {
  await page.route('**/api/v1/elo/attempt', (r) => r.fulfill({ json: { ...fallo, rank_changed: true } }))
  await page.getByRole('textbox').fill('[4, 8]')
  await page.getByRole('button', { name: 'Evaluar respuesta' }).click()
  await expect(page.getByRole('dialog')).toContainText('Bajaste de rango')
  await expect(page.getByRole('dialog')).not.toContainText('Nuevo rango')
})

test('ver solucion pide confirmacion antes de mostrarla', async ({ page }) => {
  await page.getByRole('button', { name: 'Ver solución' }).click()
  await expect(page.getByText('Cuenta como fallo y baja tu ELO.')).toBeVisible()
  await expect(page.getByText('[4, 9]', { exact: true })).toBeHidden()
  await page.getByRole('button', { name: 'Sí, mostrar' }).click()
  await expect(page.getByText('[4, 9]', { exact: true })).toBeVisible()
  await expect(page.getByText('Imprime la lista.')).toBeVisible()
})
