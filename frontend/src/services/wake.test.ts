import { describe, it, expect, vi, beforeEach } from 'vitest'

const getMock = vi.fn()
vi.mock('./api', () => ({ api: { get: (...args: unknown[]) => getMock(...args) } }))

import { getWithWake } from './wake'

const res = (status: number) => ({ status, ok: status >= 200 && status < 300 }) as Response

describe('getWithWake — cold start del backend', () => {
  beforeEach(() => getMock.mockReset())

  it('reintenta ante 502 y avisa que el servidor esta despertando', async () => {
    getMock.mockResolvedValueOnce(res(502)).mockResolvedValueOnce(res(200))
    const onWaking = vi.fn()
    const r = await getWithWake('/x', { onWaking, retryDelayMs: 0, slowAfterMs: 60000 })
    expect(r.status).toBe(200)
    expect(getMock).toHaveBeenCalledTimes(2)
    expect(onWaking).toHaveBeenCalledTimes(1)
  })

  it('reintenta ante error de red', async () => {
    getMock.mockRejectedValueOnce(new Error('network')).mockResolvedValueOnce(res(200))
    const r = await getWithWake('/x', { retryDelayMs: 0 })
    expect(r.status).toBe(200)
  })

  it('no reintenta otros errores (404) ni avisa si responde rapido', async () => {
    getMock.mockResolvedValueOnce(res(404))
    const onWaking = vi.fn()
    const r = await getWithWake('/x', { onWaking, retryDelayMs: 0 })
    expect(r.status).toBe(404)
    expect(getMock).toHaveBeenCalledTimes(1)
    expect(onWaking).not.toHaveBeenCalled()
  })

  it('se rinde tras agotar los reintentos y devuelve la ultima respuesta', async () => {
    getMock.mockResolvedValue(res(503))
    const r = await getWithWake('/x', { retries: 2, retryDelayMs: 0 })
    expect(r.status).toBe(503)
    expect(getMock).toHaveBeenCalledTimes(3)
  })
})
