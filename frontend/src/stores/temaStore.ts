/**
 * Modo claro u oscuro. Sin eleccion guardada se sigue al sistema (y sus
 * cambios). El script de index.html aplica la misma regla antes de pintar.
 */

import { create } from 'zustand'

export type Modo = 'claro' | 'oscuro'

export const CLAVE_MODO = 'pycode:tema'
const COLOR_BARRA: Record<Modo, string> = { claro: '#163A2E', oscuro: '#0B1712' }

const consultaOscuro = () =>
  typeof window.matchMedia === 'function'
    ? window.matchMedia('(prefers-color-scheme: dark)')
    : null

export function modoGuardado(): Modo | null {
  try {
    const valor = localStorage.getItem(CLAVE_MODO)
    return valor === 'claro' || valor === 'oscuro' ? valor : null
  } catch {
    return null
  }
}

const modoDelSistema = (): Modo => (consultaOscuro()?.matches ? 'oscuro' : 'claro')

export const modoInicial = (): Modo => modoGuardado() ?? modoDelSistema()

export function aplicarModo(modo: Modo): void {
  document.documentElement.classList.toggle('dark', modo === 'oscuro')
  document.querySelector('meta[name="theme-color"]')?.setAttribute('content', COLOR_BARRA[modo])
}

interface TemaState {
  modo: Modo
  alternar: () => void
}

export const useTemaStore = create<TemaState>((set, get) => ({
  modo: modoInicial(),
  alternar: () => {
    const modo: Modo = get().modo === 'oscuro' ? 'claro' : 'oscuro'
    try {
      localStorage.setItem(CLAVE_MODO, modo)
    } catch {
      // Modo privado: la eleccion vale para esta sesion.
    }
    aplicarModo(modo)
    set({ modo })
  },
}))

/** Aplica el modo actual y escucha al sistema mientras no haya eleccion. */
export function iniciarTema(): () => void {
  const modo = modoInicial()
  aplicarModo(modo)
  useTemaStore.setState({ modo })

  const consulta = consultaOscuro()
  if (!consulta?.addEventListener) return () => {}
  const alCambiar = () => {
    if (modoGuardado()) return
    const nuevo = modoDelSistema()
    aplicarModo(nuevo)
    useTemaStore.setState({ modo: nuevo })
  }
  consulta.addEventListener('change', alCambiar)
  return () => consulta.removeEventListener('change', alCambiar)
}
