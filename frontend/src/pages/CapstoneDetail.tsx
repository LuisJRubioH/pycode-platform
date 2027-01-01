import React, { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useParams, useSearchParams } from 'react-router-dom'
import {
  ArrowLeft,
  CheckCircle2,
  Clock,
  Copy,
  Download,
  Edit3,
  Eye,
  FileText,
  Loader2,
  PlayCircle,
  Trophy,
  XCircle,
} from 'lucide-react'
import toast from 'react-hot-toast'
import AvisoSandbox from '../components/AvisoSandbox'
import Markdown from '../components/Markdown'
import { leerDesde } from '../services/volver'
import { api } from '../services/api'
import {
  borrarBorrador,
  guardarBorrador,
  leerBorrador,
  type Archivos,
} from '../services/borradorProyecto'
import { getSandbox } from '../sandbox/PyodideSandbox'
import { isSandboxInterruption } from '../services/codeRunner'
import type { HiddenTest, TestVerdict } from '../sandbox/types'

interface CapstoneRequirement {
  id: string
  text: string
}

interface CapstoneFile {
  path: string
  content: string
  editable: boolean
}

interface CapstoneDetailPayload {
  id: number
  slug: string
  track: string
  title: string
  short_description: string
  description: string
  requirements: CapstoneRequirement[]
  starter_files: CapstoneFile[]
  tests_total: number
  estimated_hours: number
  difficulty: string
  order_index: number
}

interface SubmissionPayload {
  id: number
  capstone_id: number
  status: string
  tests_passed: number
  tests_total: number
  test_results: unknown
  files?: Archivos
  created_at: string
}

const DIFFICULTY_LABEL: Record<string, string> = {
  beginner: 'Principiante',
  intermediate: 'Intermedio',
  advanced: 'Avanzado',
}

const TRACK_LABEL: Record<string, string> = {
  'track-1': 'Track 1 · Python',
  'track-2': 'Track 2 · Python para ciencia de datos',
  'track-3': 'Track 3 · ML Clásico',
  'track-4': 'Track 4 · Deep Learning',
  'track-5': 'Track 5 · AI Engineering',
  'track-6': 'Track 6 · MLOps',
  'track-7': 'Estadística 1 · Estadística descriptiva con Python',
  'track-8': 'Estadística 2 · Probabilidad con Python',
  'track-9': 'Estadística 3 · Inferencia estadística con Python',
  'track-10': 'Estadística 4 · Estadística bayesiana con Python',
}

/** Los archivos del proyecto con lo que el alumno ya escribio encima. */
const conTrabajo = (iniciales: CapstoneFile[], trabajo?: Archivos | null): Archivos =>
  Object.fromEntries(iniciales.map((f) => [f.path, trabajo?.[f.path] ?? f.content]))

const iguales = (a: Archivos, b: Archivos) => Object.keys(a).every((ruta) => a[ruta] === b[ruta])

const CapstoneDetail: React.FC = () => {
  const { slug } = useParams()
  // Con `desde`, el "Volver" lo pone el Layout hacia el origen real.
  const [params] = useSearchParams()
  const volverPropio = !leerDesde(params)
  const [capstone, setCapstone] = useState<CapstoneDetailPayload | null>(null)
  const [submission, setSubmission] = useState<SubmissionPayload | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  // Estado de edicion de archivos: ruta -> contenido editado
  const [editedFiles, setEditedFiles] = useState<Archivos>({})
  // Lo ultimo que hay en pantalla, para saber al terminar un envio si se siguio
  // editando mientras corrian los tests.
  const enPantalla = useRef<Archivos>({})
  const [sinGuardar, setSinGuardar] = useState(false)
  // El borrador que se dejo para abrir el ultimo envio, por si se arrepiente.
  const [borradorApartado, setBorradorApartado] = useState<Archivos | null>(null)
  const [avisoEnvio, setAvisoEnvio] = useState(false)
  const [editingFile, setEditingFile] = useState<Record<string, boolean>>({})
  // Estado del envio
  const [submitting, setSubmitting] = useState(false)
  const [submitPhase, setSubmitPhase] = useState<string>('')
  const [lastVerdicts, setLastVerdicts] = useState<TestVerdict[] | null>(null)

  const mostrar = (archivos: Archivos) => {
    enPantalla.current = archivos
    setEditedFiles(archivos)
  }

  // Todo cambio del alumno pasa por aqui: se ve y queda guardado.
  const cambiar = (archivos: Archivos) => {
    mostrar(archivos)
    setBorradorApartado(null)
    if (slug) setSinGuardar(!guardarBorrador(slug, archivos))
  }

  useEffect(() => {
    if (!slug) return
    const load = async () => {
      setLoading(true)
      setError('')
      try {
        const [detailRes, subRes] = await Promise.all([
          api.get(`/capstones/${slug}`),
          api.get(`/capstones/${slug}/my-submission`),
        ])

        if (!detailRes.ok) {
          if (detailRes.status === 404) {
            setError('Este capstone no existe.')
          } else {
            setError('No pudimos cargar el capstone.')
          }
          setCapstone(null)
          return
        }
        const detail = (await detailRes.json()) as CapstoneDetailPayload
        setCapstone(detail)
        const sub = subRes.ok ? ((await subRes.json()) as SubmissionPayload) : null
        setSubmission(sub)
        // 404 = todavia no hay envios. Otro fallo si hay que decirlo: el alumno
        // creeria que perdio su trabajo.
        setAvisoEnvio(!subRes.ok && subRes.status !== 404)
        // Primero el borrador; si no hay, el ultimo envio; si no, los iniciales.
        const archivos = conTrabajo(detail.starter_files, leerBorrador(slug) ?? sub?.files)
        enPantalla.current = archivos
        setEditedFiles(archivos)
        setBorradorApartado(null)
        setSinGuardar(false)
      } catch (loadError) {
        console.error('Error loading capstone:', loadError)
        setError('No pudimos cargar el capstone.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [slug])

  const copyToClipboard = async (content: string, label: string) => {
    try {
      await navigator.clipboard.writeText(content)
      toast.success(`Copiado: ${label}`)
    } catch {
      toast.error('No se pudo copiar al portapapeles')
    }
  }

  const downloadFile = (path: string, content: string) => {
    const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = path
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    URL.revokeObjectURL(url)
  }

  const downloadAll = () => {
    if (!capstone) return
    capstone.starter_files.forEach((f) =>
      downloadFile(f.path, editedFiles[f.path] ?? f.content),
    )
  }

  const toggleEdit = (path: string) => {
    setEditingFile((prev) => ({ ...prev, [path]: !prev[path] }))
  }

  const resetFile = (path: string) => {
    const starter = capstone?.starter_files.find((f) => f.path === path)
    if (!starter) return
    cambiar({ ...editedFiles, [path]: starter.content })
    toast.success(`Reseteado: ${path}`)
  }

  const submitCapstone = async () => {
    if (!capstone || submitting) return
    setSubmitting(true)
    setLastVerdicts(null)
    try {
      // 1) Pide los hidden_tests
      setSubmitPhase('Cargando tests...')
      const testsRes = await api.get(`/capstones/${capstone.slug}/hidden-tests`)
      if (!testsRes.ok) {
        toast.error('No se pudo obtener los tests del capstone.')
        return
      }
      const testsBody = (await testsRes.json()) as { tests: HiddenTest[] }

      // 2) Arranca Pyodide y corre los tests con el contenido editado
      setSubmitPhase('Inicializando Pyodide...')
      const sandbox = getSandbox()
      await sandbox.init()

      setSubmitPhase('Ejecutando tests en el navegador...')
      const files = capstone.starter_files.map((f) => ({
        path: f.path,
        content: editedFiles[f.path] ?? f.content,
      }))
      const result = await sandbox.runCapstoneTests(files, testsBody.tests)
      setLastVerdicts(result.verdicts)

      // 3) Envia el resultado al backend
      setSubmitPhase('Guardando resultado...')
      const postRes = await api.post(
        `/capstones/${capstone.slug}/submissions`,
        {
          files,
          tests_passed: result.passed,
          tests_total: result.total,
          test_results: result.verdicts.map((v) => ({
            name: v.name,
            passed: v.passed,
            error_message: v.errorMessage ?? null,
          })),
        },
      )
      if (!postRes.ok) {
        const txt = await postRes.text()
        toast.error(`Error al guardar: ${txt.slice(0, 120)}`)
        return
      }
      const saved = (await postRes.json()) as SubmissionPayload
      const enviado = conTrabajo(
        capstone.starter_files,
        Object.fromEntries(files.map((f) => [f.path, f.content])),
      )
      setSubmission({ ...saved, files: enviado })
      setAvisoEnvio(false)
      // Ya esta en la cuenta. Si siguio editando, el borrador es lo mas nuevo.
      if (iguales(enPantalla.current, enviado)) {
        borrarBorrador(capstone.slug)
        setSinGuardar(false)
      }
      if (saved.status === 'passed') {
        toast.success(`Capstone aprobado · ${saved.tests_passed}/${saved.tests_total} tests`)
      } else {
        toast(`Resultado guardado · ${saved.tests_passed}/${saved.tests_total} tests`, {
          icon: 'i',
        })
      }
    } catch (err) {
      if (isSandboxInterruption(err)) {
        // Bucle infinito en algun archivo: el mensaje ya explica que paso.
        toast.error(err.message, { duration: 8000 })
      } else {
        console.error('Error enviando capstone:', err)
        toast.error('Error durante la evaluación. Revisa la consola.')
      }
    } finally {
      setSubmitting(false)
      setSubmitPhase('')
    }
  }

  const abrirUltimoEnvio = () => {
    if (!capstone || !submission?.files) return
    setBorradorApartado(editedFiles)
    mostrar(conTrabajo(capstone.starter_files, submission.files))
    borrarBorrador(capstone.slug)
    setSinGuardar(false)
  }

  const submissionBadge = useMemo(() => {
    if (!submission) return null
    if (submission.status === 'passed') {
      return (
        <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-exito-fondo text-exito text-sm font-medium">
          <CheckCircle2 className="h-4 w-4" />
          Aprobado · {submission.tests_passed}/{submission.tests_total} tests
        </span>
      )
    }
    if (submission.status === 'failed') {
      return (
        <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-error-fondo text-error text-sm font-medium">
          <XCircle className="h-4 w-4" />
          En progreso · {submission.tests_passed}/{submission.tests_total} tests
        </span>
      )
    }
    return (
      <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-superficie-2 text-texto text-sm font-medium">
        {submission.status} · {submission.tests_passed}/{submission.tests_total}
      </span>
    )
  }, [submission])

  if (loading) {
    return <div role="status" className="card p-6 text-sm text-texto-suave">
        Cargando capstone...
      </div>
  }

  if (error || !capstone) {
    return (
      <div className="space-y-4">
        <div
          role="alert"
          className="rounded-xl border border-error bg-error-fondo p-4 text-sm text-error"
        >
          {error || 'Capstone no disponible.'}
        </div>
        <Link to="/competencias" className="btn-secondary inline-flex">
          <ArrowLeft className="h-4 w-4 mr-2" />
          Volver a competencias
        </Link>
      </div>
    )
  }

  const delEnvio = submission?.files && conTrabajo(capstone.starter_files, submission.files)
  const distintoDelEnvio = !!delEnvio && !iguales(delEnvio, editedFiles)

  return (
    <div className="space-y-8">
      <div className="flex items-start justify-between flex-wrap gap-3">
        <div>
          <p className="text-xs uppercase tracking-wide text-texto-suave">
            {TRACK_LABEL[capstone.track] || capstone.track} · Capstone
          </p>
          <h1 className="text-3xl font-bold text-texto flex items-center gap-2 mt-1">
            <Trophy className="h-7 w-7 text-aviso" />
            {capstone.title}
          </h1>
          <p className="text-texto-suave mt-2 max-w-3xl">{capstone.short_description}</p>
        </div>
        <div className="text-right">
          <p className="text-xs text-texto-suave">Dificultad</p>
          <p className="text-lg font-semibold text-texto">
            {DIFFICULTY_LABEL[capstone.difficulty] || capstone.difficulty}
          </p>
          <p className="text-xs text-texto-suave flex items-center justify-end gap-1 mt-1">
            <Clock className="h-3 w-3" />~{capstone.estimated_hours} h
          </p>
        </div>
      </div>

      <div className="flex items-center justify-between flex-wrap gap-3">
        {volverPropio && (
          <Link to="/competencias" className="btn-secondary inline-flex">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Volver a competencias
          </Link>
        )}
        {submissionBadge}
      </div>

      <div className="card p-6">
        <Markdown className="prose prose-slate max-w-none">{capstone.description || ''}</Markdown>
      </div>

      <div className="card p-6 space-y-4">
        <h2 className="text-xl font-semibold text-texto">
          Requisitos ({capstone.requirements.length})
        </h2>
        <ul className="space-y-3">
          {capstone.requirements.map((req) => (
            <li
              key={req.id}
              className="flex items-start gap-3 rounded-lg border border-linea bg-fondo p-3"
            >
              <span className="shrink-0 inline-flex items-center justify-center min-w-[2.5rem] h-7 rounded-full bg-superficie-2 text-enlace text-xs font-bold">
                {req.id}
              </span>
              {/* Los requisitos usan `codigo` y **negritas**: sin Markdown se veian los signos. */}
              <Markdown className="prose prose-sm prose-slate max-w-none min-w-0 text-texto prose-p:my-0">
                {req.text}
              </Markdown>
            </li>
          ))}
        </ul>
      </div>

      <div className="card p-6 space-y-4">
        <div className="flex items-center justify-between flex-wrap gap-3">
          <h2 className="text-xl font-semibold text-texto">
            Archivos del proyecto ({capstone.starter_files.length})
          </h2>
          {capstone.starter_files.length > 1 && (
            <button onClick={downloadAll} className="btn-secondary text-sm">
              <Download className="h-4 w-4 mr-2" />
              Descargar todos
            </button>
          )}
        </div>
        <p className="text-sm text-texto-suave">
          Descarga el scaffolding y completa los <code>TODO</code> en tu editor favorito. Cuando termines, podrás enviar el proyecto y la plataforma correrá {capstone.tests_total} tests ocultos sobre tu código.
        </p>
        {avisoEnvio && (
          <p role="alert" className="rounded-lg bg-aviso-fondo p-3 text-sm text-aviso">
            No pudimos cargar tu último envío. Recarga la página antes de seguir.
          </p>
        )}
        {sinGuardar ? (
          <p role="alert" className="rounded-lg bg-aviso-fondo p-3 text-sm text-aviso">
            Este navegador no pudo guardar tus cambios. Descarga los archivos para no perderlos.
          </p>
        ) : (
          <div className="flex flex-wrap items-center gap-3 text-sm text-texto-suave">
            <p>Tus cambios se guardan en este navegador. Al enviar, quedan en tu cuenta.</p>
            {distintoDelEnvio && (
              <button onClick={abrirUltimoEnvio} className="btn-secondary text-sm">
                Abrir mi último envío
              </button>
            )}
            {borradorApartado && (
              <button onClick={() => cambiar(borradorApartado)} className="btn-secondary text-sm">
                Volver a mi borrador
              </button>
            )}
          </div>
        )}
        <div className="space-y-4">
          {capstone.starter_files.map((file) => {
            const editing = !!editingFile[file.path]
            const content = editedFiles[file.path] ?? file.content
            const isDirty = content !== file.content
            return (
              <div
                key={file.path}
                className="rounded-xl border border-linea overflow-hidden"
              >
                <div className="flex items-center justify-between bg-superficie-2 px-4 py-2">
                  <span className="flex items-center gap-2 text-sm font-mono font-semibold text-texto">
                    <FileText className="h-4 w-4" />
                    <span>{file.path}</span>
                    {isDirty && (
                      <span className="text-[10px] uppercase font-bold text-aviso px-1.5 py-0.5 rounded bg-aviso-fondo">
                        modificado
                      </span>
                    )}
                  </span>
                  <div className="flex gap-2">
                    {file.editable && (
                      <button
                        onClick={() => toggleEdit(file.path)}
                        className="text-xs px-2 py-1 rounded border border-borde-control hover:bg-superficie"
                      >
                        {editing ? (
                          <>
                            <Eye className="inline h-3 w-3 mr-1" />
                            Ver
                          </>
                        ) : (
                          <>
                            <Edit3 className="inline h-3 w-3 mr-1" />
                            Editar
                          </>
                        )}
                      </button>
                    )}
                    {isDirty && (
                      <button
                        onClick={() => resetFile(file.path)}
                        className="text-xs px-2 py-1 rounded border border-borde-control hover:bg-superficie"
                      >
                        Reset
                      </button>
                    )}
                    <button
                      onClick={() => copyToClipboard(content, file.path)}
                      className="text-xs px-2 py-1 rounded border border-borde-control hover:bg-superficie"
                    >
                      <Copy className="inline h-3 w-3 mr-1" />
                      Copiar
                    </button>
                    <button
                      onClick={() => downloadFile(file.path, content)}
                      className="text-xs px-2 py-1 rounded border border-borde-control hover:bg-superficie"
                    >
                      <Download className="inline h-3 w-3 mr-1" />
                      Descargar
                    </button>
                  </div>
                </div>
                {editing ? (
                  <textarea
                    value={content}
                    onChange={(e) =>
                      cambiar({ ...editedFiles, [file.path]: e.target.value })
                    }
                    className="w-full bg-tablero text-texto-tablero text-xs font-mono p-4 min-h-[20rem] focus:outline-none focus:ring-2 focus:ring-inset focus:ring-acento"
                    aria-label={`Editar ${file.path}`}
                    spellCheck={false}
                  />
                ) : (
                  <pre className="bg-tablero text-texto-tablero text-xs p-4 overflow-x-auto max-h-80">
                    <code>{content}</code>
                  </pre>
                )}
              </div>
            )
          })}
        </div>
      </div>

      <div className="card p-6 space-y-3 border-dashed border-2 border-aviso bg-aviso-fondo">
        <h2 className="text-lg font-semibold text-aviso flex items-center gap-2">
          <Trophy className="h-5 w-5" />
          Enviar capstone
        </h2>
        <p className="text-sm text-aviso">
          Editas los archivos arriba (botón "Editar" en cada uno) y al pulsar
          "Enviar capstone" la plataforma corre los {capstone.tests_total} tests
          ocultos directamente en tu navegador vía Pyodide. El resultado se
          guarda en tu progreso.
        </p>
        <button
          onClick={submitCapstone}
          disabled={submitting}
          className="btn-primary inline-flex items-center gap-2 disabled:cursor-not-allowed"
        >
          {submitting ? (
            <>
              <Loader2 className="h-4 w-4 animate-spin" />
              {submitPhase || 'Enviando...'}
            </>
          ) : (
            <>
              <PlayCircle className="h-4 w-4" />
              Enviar capstone
            </>
          )}
        </button>
        {submitting && <AvisoSandbox />}

        <p role="status" className="sr-only">
          {submitting
            ? submitPhase || 'Enviando...'
            : lastVerdicts
              ? `Resultado: ${lastVerdicts.filter((v) => v.passed).length} de ${lastVerdicts.length} tests aprobados`
              : ''}
        </p>

        {lastVerdicts && (
          <div className="mt-4 space-y-2">
            <h3 className="text-sm font-semibold text-aviso">
              Resultado de los tests ({lastVerdicts.filter((v) => v.passed).length}/
              {lastVerdicts.length})
            </h3>
            <ul className="space-y-1">
              {lastVerdicts.map((v, idx) => (
                <li
                  key={`${v.name}-${idx}`}
                  className={`text-xs flex items-start gap-2 p-2 rounded ${
                    v.passed ? 'bg-exito-fondo text-exito' : 'bg-error-fondo text-error'
                  }`}
                >
                  {v.passed ? (
                    <CheckCircle2 className="h-4 w-4 mt-0.5 flex-shrink-0 text-exito" aria-label="Aprobado" />
                  ) : (
                    <XCircle className="h-4 w-4 mt-0.5 flex-shrink-0 text-error" aria-label="Fallado" />
                  )}
                  <div className="flex-1 min-w-0">
                    <p className="font-medium">{v.name}</p>
                    {!v.passed && v.errorMessage && (
                      <pre className="mt-1 whitespace-pre-wrap text-[11px] font-mono text-error">
                        {v.errorMessage}
                      </pre>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  )
}

export default CapstoneDetail
