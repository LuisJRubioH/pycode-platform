import { describe, expect, it, vi } from 'vitest'
import { render, screen, within } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import LessonDetail from './LessonDetail'

const get = vi.hoisted(() => vi.fn())
vi.mock('../services/api', () => ({ api: { get } }))

const practica = (id: number, title: string, section_anchor: string | null) => ({
  id,
  lesson_id: 1,
  title,
  description: '',
  instructions: '',
  starter_code: '',
  difficulty: 'easy',
  points: 10,
  order: id,
  hints: [],
  completed: false,
  exercise_type: 'code',
  spec: null,
  section_anchor,
})

async function abrir(exercises: ReturnType<typeof practica>[]) {
  get.mockResolvedValue({
    ok: true,
    json: async () => ({
      id: 1,
      title: 'Lección',
      description: '',
      content: '## Indexación básica\n\nUno.\n\n## Resumen\n\nDos.',
      difficulty: 'easy',
      category: 'numpy',
      estimated_duration: 10,
      prerequisites: [],
      exercises,
      progress: 0,
      status: 'not_started',
    }),
  })
  render(
    <MemoryRouter initialEntries={['/lessons/1']}>
      <Routes>
        <Route path="/lessons/:lessonId" element={<LessonDetail />} />
      </Routes>
    </MemoryRouter>,
  )
  await screen.findByRole('heading', { name: 'Lección' })
}
const final = () => screen.queryByRole('heading', { name: 'Ejercicios de esta lección' })

describe('LessonDetail: practicas en su seccion', () => {
  it('muestra cada practica en su seccion, y al final la suelta o la de una seccion que no existe', async () => {
    // Sin tilde a proposito: el emparejamiento no depende de ella.
    await abrir([
      practica(1, 'Dentro', 'Indexacion basica'),
      practica(2, 'Suelta', null),
      practica(3, 'Perdida', 'Otra sección'),
    ])
    const seccion = within(screen.getByRole('region', { name: 'Indexación básica' }))
    expect(seccion.getByRole('heading', { name: 'Dentro' })).toBeInTheDocument()
    expect(seccion.getByRole('link', { name: /Practicar en editor/ })).toHaveAttribute(
      'href',
      '/editor?lesson=1&exercise=1',
    )
    // El editor vuelve a este ancla.
    expect(document.getElementById('ejercicio-1')).not.toBeNull()

    const bloque = within(document.getElementById('ejercicios')!)
    expect(bloque.getAllByRole('heading', { level: 3 }).map((h) => h.textContent)).toEqual([
      'Suelta',
      'Perdida',
    ])
  })

  it('oculta el bloque final y su entrada del indice si no queda ninguna suelta', async () => {
    await abrir([practica(1, 'Dentro', 'Resumen')])
    expect(final()).toBeNull()
    expect(screen.queryByRole('link', { name: 'Ejercicios' })).toBeNull()
  })

  it('una leccion sin practicas lo sigue diciendo', async () => {
    await abrir([])
    expect(final()).toBeInTheDocument()
    expect(screen.getByText('No hay ejercicios asociados todavía.')).toBeInTheDocument()
  })
})
