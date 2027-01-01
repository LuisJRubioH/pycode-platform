import { beforeEach, describe, expect, it, vi } from 'vitest'

const getMock = vi.fn()
const putMock = vi.fn()
vi.mock('./api', () => ({
  api: { get: (u: string) => getMock(u), put: (u: string, b: unknown) => putMock(u, b) },
}))

import { useAuthStore } from '../stores/authStore'
import { getRutaActiva, getRutas, olvidarRutas, setRutaActiva } from './rutas'

const respuesta = (body: unknown) => ({ ok: true, json: async () => body })
const lista = (sugerida: string) => respuesta({ rutas: [], sugerida })

describe('peticiones de rutas compartidas', () => {
  beforeEach(() => {
    getMock.mockReset()
    putMock.mockReset()
    useAuthStore.setState({ accessToken: 'a' })
  })

  it('dos a la vez hacen una sola peticion', async () => {
    getMock.mockResolvedValue(lista('python'))
    const [uno, dos] = await Promise.all([getRutas(), getRutas()])
    expect(getMock).toHaveBeenCalledTimes(1)
    expect(uno).toEqual(dos)
  })

  it('despues de responder se vuelve a pedir', async () => {
    getMock.mockResolvedValueOnce(lista('python')).mockResolvedValueOnce(lista('data-science'))
    await getRutas()
    expect((await getRutas())?.sugerida).toBe('data-science')
  })

  it('un fallo no se queda guardado', async () => {
    getMock.mockRejectedValueOnce(new Error('red')).mockResolvedValueOnce(lista('python'))
    expect(await getRutas()).toBeNull()
    expect((await getRutas())?.sugerida).toBe('python')
  })

  it('otra sesion no recibe la respuesta de la anterior', async () => {
    getMock.mockResolvedValueOnce(lista('python')).mockResolvedValueOnce(lista('data-science'))
    const anterior = getRutas()
    useAuthStore.setState({ accessToken: 'b' })
    expect((await getRutas())?.sugerida).toBe('data-science')
    expect((await anterior)?.sugerida).toBe('python')
  })

  it('tras completar algo se pide de nuevo aunque haya una en camino', async () => {
    getMock.mockResolvedValue(lista('python'))
    const anterior = getRutas()
    olvidarRutas()
    await Promise.all([anterior, getRutas()])
    expect(getMock).toHaveBeenCalledTimes(2)
  })

  it('tras cambiar de ruta no se usa la respuesta anterior', async () => {
    getMock
      .mockResolvedValueOnce(respuesta({ route: 'python' }))
      .mockResolvedValueOnce(respuesta({ route: 'data-science' }))
    putMock.mockResolvedValue(respuesta({}))
    const anterior = getRutaActiva()
    await setRutaActiva('data-science')
    expect(await getRutaActiva()).toBe('data-science')
    await anterior
  })
})
