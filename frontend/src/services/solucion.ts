import { api } from './api'

export interface Solucion {
  correct_output: string
  explanation: string
  elo_delta_user: number
  user_elo_after: number
}

export async function pedirSolucion(puzzleId: number): Promise<Solucion | null> {
  try {
    const res = await api.post(`/elo/puzzles/${puzzleId}/solution`)
    return res.ok ? await res.json() : null
  } catch {
    return null
  }
}
