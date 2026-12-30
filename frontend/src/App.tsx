import { Component, lazy, Suspense, useEffect, type ErrorInfo, type ReactNode } from 'react'
import { Routes, Route, useLocation } from 'react-router-dom'
import { Toaster } from 'react-hot-toast'
import Layout from './components/Layout'
import RequiereRuta from './components/RequiereRuta'
import { useAuthStore } from './stores/authStore'
import { iniciarTema, useTemaStore } from './stores/temaStore'
import './index.css'

// Cada pagina se descarga al visitarla. Antes todo iba en un unico JS de
// 1,1 MB: quien entraba a /login descargaba tambien recharts (Dashboard),
// react-markdown con highlight.js (lecciones, retos) y el resto de paginas.
const Home = lazy(() => import('./pages/Home'))
const Login = lazy(() => import('./pages/Login'))
const Register = lazy(() => import('./pages/Register'))
const ForgotPassword = lazy(() => import('./pages/ForgotPassword'))
const ResetPassword = lazy(() => import('./pages/ResetPassword'))
const Dashboard = lazy(() => import('./pages/Dashboard'))
const CodeEditor = lazy(() => import('./pages/CodeEditor'))
const Lessons = lazy(() => import('./pages/Lessons'))
const LessonDetail = lazy(() => import('./pages/LessonDetail'))
const Competencies = lazy(() => import('./pages/Competencies'))
const CapstoneDetail = lazy(() => import('./pages/CapstoneDetail'))
const CertificateVerify = lazy(() => import('./pages/CertificateVerify'))
const TutorChat = lazy(() => import('./pages/TutorChat'))
const Challenges = lazy(() => import('./pages/Challenges'))
const Puzzles = lazy(() => import('./pages/Puzzles'))
const InterviewProblems = lazy(() => import('./pages/InterviewProblems'))
const EligeRuta = lazy(() => import('./pages/EligeRuta'))
const Referencia = lazy(() => import('./pages/Referencia'))

function CargandoPagina() {
  return (
    <div role="status" className="card p-6 text-sm text-texto-suave">
      Cargando...
    </div>
  )
}

// Si el chunk de una pagina no llega (sin red, o un deploy lo borro y la
// recarga automatica de main.tsx ya se intento), React.lazy lanza. Sin este
// limite, el error desmontaba la app entera y quedaba la pantalla en blanco.
class LimiteDePagina extends Component<{ children: ReactNode }, { error: boolean }> {
  state = { error: false }

  static getDerivedStateFromError() {
    return { error: true }
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error('No se pudo mostrar la pagina:', error, info.componentStack)
  }

  render() {
    if (!this.state.error) return this.props.children
    return (
      <div role="alert" className="card p-6 space-y-3">
        <p className="font-semibold text-texto">No se pudo cargar esta pagina.</p>
        <p className="text-sm text-texto-suave">
          Puede que se haya publicado una version nueva de PyCode o que falle la conexion.
        </p>
        <button onClick={() => window.location.reload()} className="btn-primary">
          Recargar
        </button>
      </div>
    )
  }
}

// React reutiliza el limite al cambiar de ruta (mismo tipo, misma posicion) y
// con el su estado de error: sin la clave, tras un fallo todas las paginas
// seguian mostrando el aviso. Se usa el pathname y no la URL entera para que el
// editor, que cambia de ejercicio con ?lesson=, no se remonte.
function LimiteConRuta({ children }: { children: ReactNode }) {
  const { pathname } = useLocation()
  // La Referencia tampoco se remonta al cambiar de entrada: su panel se cerraria.
  const clave = pathname.startsWith('/referencia') ? '/referencia' : pathname
  return <LimiteDePagina key={clave}>{children}</LimiteDePagina>
}

// El Suspense va dentro de cada ruta y no alrededor de <Routes>: asi la barra
// de navegacion (Layout) se queda en pantalla mientras llega la pagina.
const pagina = (Pagina: React.ComponentType) => (
  <LimiteConRuta>
    <Suspense fallback={<CargandoPagina />}>
      <Pagina />
    </Suspense>
  </LimiteConRuta>
)

// Con clave propia: sin ella React reutilizaria el guardia al pasar de una
// pagina a otra y no volveria a consultar la ruta.
const paginaConRuta = (clave: string, Pagina: React.ComponentType) => (
  <RequiereRuta key={clave}>{pagina(Pagina)}</RequiereRuta>
)

// Paginas que aun usan colores fijos: se muestran siempre en claro para que en
// modo oscuro no queden ilegibles. Quitar de aqui al convertirlas.
const paginaClara = (Pagina: React.ComponentType) => (
  <div className="tema-claro rounded-lg p-2 sm:p-4">{pagina(Pagina)}</div>
)

function App() {
  useEffect(() => iniciarTema(), [])
  const modo = useTemaStore((s) => s.modo)

  // Tras recargar solo quedan los tokens: se pide el usuario una vez.
  useEffect(() => {
    void useAuthStore.getState().checkAuth()
  }, [])

  return (
    <>
      <Toaster
        position="top-right"
        toastOptions={{
          style:
            modo === 'oscuro'
              ? { background: 'var(--superficie-2)', color: 'var(--texto)' }
              : undefined,
        }}
      />
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={pagina(Home)} />
          <Route path="login" element={pagina(Login)} />
          <Route path="register" element={pagina(Register)} />
          <Route path="forgot-password" element={pagina(ForgotPassword)} />
          <Route path="reset-password" element={pagina(ResetPassword)} />
          <Route path="dashboard" element={paginaConRuta('dashboard', Dashboard)} />
          <Route path="elige-ruta" element={pagina(EligeRuta)} />
          <Route path="editor" element={pagina(CodeEditor)} />
          <Route path="lessons" element={paginaConRuta('lessons', Lessons)} />
          <Route path="lessons/:lessonId" element={pagina(LessonDetail)} />
          <Route path="referencia/:tema?/:entrada?" element={pagina(Referencia)} />
          <Route path="competencias" element={paginaClara(Competencies)} />
          <Route path="capstones/:slug" element={paginaClara(CapstoneDetail)} />
          <Route path="verify/:code" element={paginaClara(CertificateVerify)} />
          <Route path="challenges" element={paginaClara(Challenges)} />
          <Route path="puzzles" element={paginaClara(Puzzles)} />
          <Route path="interview" element={paginaClara(InterviewProblems)} />
          <Route path="tutor" element={paginaClara(TutorChat)} />
        </Route>
      </Routes>
    </>
  )
}

export default App
