/** Color de un rango ELO, acercado al color de texto para que se lea en claro y en oscuro. */
export const colorRango = (color: string): string =>
  `color-mix(in srgb, ${color} 45%, var(--texto))`
