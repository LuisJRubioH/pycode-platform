/**
 * Identidad de la cuenta detras de un token. Solo sirve para no mezclar
 * sesiones en el cliente: la firma la comprueba el backend.
 */
export function accountOf(token: string): string | null {
  try {
    const payload = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const sub = JSON.parse(atob(payload)).sub
    return sub === undefined ? null : String(sub)
  } catch {
    return null
  }
}

export function sameAccount(a: string | null, b: string | null): boolean {
  if (!a || !b) return false
  if (a === b) return true
  const account = accountOf(a)
  return account !== null && account === accountOf(b)
}
