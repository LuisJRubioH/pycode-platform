import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { RunResult } from './types'

// Pyodide falso: `carga` y `codigo` son lo que tardan las librerias y el alumno.
const tarda = vi.hoisted(() => ({ carga: 0, codigo: 0, fallo: '', corridos: [] as string[] }))
const expuesto = vi.hoisted(() => ({
  kernel: null as unknown as {
    init(avisar?: (t: string) => void): Promise<unknown>
    run(r: { code: string; timeoutMs: number }): Promise<RunResult>
  },
}))
const espera = (ms: number) => new Promise((ok) => setTimeout(ok, ms))

vi.mock('comlink', () => ({
  expose: (kernel: typeof expuesto.kernel) => {
    expuesto.kernel = kernel
  },
}))
vi.mock('pyodide', () => ({
  loadPyodide: async () => ({
    version: 'falsa',
    loadedPackages: {},
    globals: { get: () => undefined, set: () => {} },
    registerJsModule: () => {},
    setStdout: () => {},
    setStderr: () => {},
    runPython: () => '',
    loadPackage: async () => {},
    loadPackagesFromImports: async (
      _codigo: string,
      avisos: { messageCallback(m: string): void; errorCallback(m: string): void },
    ) => {
      avisos.messageCallback('Loading matplotlib, numpy, openblas')
      await espera(tarda.carga)
      if (tarda.fallo) avisos.errorCallback(tarda.fallo)
    },
    runPythonAsync: (codigo: string) => {
      tarda.corridos.push(codigo)
      return codigo === 'codigo del alumno' ? espera(tarda.codigo) : Promise.resolve('')
    },
  }),
}))

import './pyodideWorker'

describe('limite de tiempo del boton Ejecutar', () => {
  beforeEach(() => vi.useFakeTimers())
  afterEach(() => vi.useRealTimers())

  const correr = async (carga: number, codigo: number) => {
    Object.assign(tarda, { carga, codigo })
    const p = expuesto.kernel.run({ code: 'codigo del alumno', timeoutMs: 30_000 })
    await vi.advanceTimersByTimeAsync(carga + codigo + 30_000)
    return p
  }

  it('descargar las librerias no gasta el tiempo del alumno', async () => {
    expect(await correr(45_000, 1_000)).toMatchObject({ ok: true, timedOut: false })
    expect(await correr(20_000, 20_000)).toMatchObject({ ok: true, timedOut: false })
  })

  it('el codigo que se pasa del limite se corta igual', async () => {
    expect(await correr(45_000, 31_000)).toMatchObject({ ok: false, timedOut: true })
  })
})

describe('descarga de librerias', () => {
  afterEach(() => {
    tarda.fallo = ''
  })

  it('avisa de lo que baja y se calla antes de correr el codigo', async () => {
    Object.assign(tarda, { carga: 0, codigo: 0 })
    const avisos: string[] = []
    await expuesto.kernel.init((t) => avisos.push(t))
    await expuesto.kernel.run({ code: 'codigo del alumno', timeoutMs: 1_000 })

    expect(avisos).toEqual(['Descargando numpy, matplotlib', ''])
  })

  it('si una libreria no baja, no corre el codigo ni culpa al alumno', async () => {
    Object.assign(tarda, { carga: 0, codigo: 0, fallo: 'Failed to fetch', corridos: [] })
    const error = vi.spyOn(console, 'error').mockImplementation(() => {})

    await expect(
      expuesto.kernel.run({ code: 'codigo del alumno', timeoutMs: 1_000 }),
    ).rejects.toMatchObject({ name: 'DescargaError', message: expect.stringMatching(/conexión/) })
    expect(tarda.corridos).not.toContain('codigo del alumno')
    error.mockRestore()
  })
})
