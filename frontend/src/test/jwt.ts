/** Token con forma de JWT: la cuenta va en `sub`; `n` distingue las rotaciones. */
export const jwt = (sub: number, n: string) =>
  `x.${btoa(JSON.stringify({ sub: String(sub), n }))}.x`
