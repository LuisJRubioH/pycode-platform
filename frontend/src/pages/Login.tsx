import React, { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../stores/authStore'

const Login: React.FC = () => {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const navigate = useNavigate()
  const login = useAuthStore((state) => state.login)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    setError('')

    try {
      await login(email, password)
      navigate('/dashboard')
    } catch (err: unknown) {
      if (err instanceof Error) {
        setError(err.message)
      } else {
        setError('Error de conexión')
      }
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="max-w-md mx-auto">
      <div className="card p-6 sm:p-8">
        <div className="mb-6">
          <h1 className="text-2xl font-bold">Iniciar Sesión</h1>
          <p className="text-texto-suave mt-2">
            Accede a tu plataforma de aprendizaje Python
          </p>
        </div>

        {error && (
          <div role="alert" className="bg-error-fondo border border-error text-error px-4 py-3 rounded-md mb-6">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          <div>
            <label htmlFor="email" className="block text-sm font-medium text-texto mb-2">
              <div className="flex items-center gap-2">
                Email
              </div>
            </label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input"
              placeholder="tu@email.com"
              required
            />
          </div>

          <div>
            <label htmlFor="password" className="block text-sm font-medium text-texto mb-2">
              <div className="flex items-center gap-2">
                Contraseña
              </div>
            </label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="input"
              placeholder="••••••••"
              required
            />
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className="w-full btn-primary disabled:opacity-50"
          >
            {isLoading ? 'Iniciando sesión...' : 'Iniciar Sesión'}
          </button>
        </form>

        <p className="text-sm text-texto-suave mt-6">
          <Link
            to="/forgot-password"
            className="text-enlace underline-offset-2 hover:underline font-bold"
          >
            ¿Olvidaste tu contraseña?
          </Link>
        </p>

        <p className="text-sm text-texto-suave mt-3">
          ¿No tienes cuenta?{' '}
          <Link to="/register" className="text-enlace underline-offset-2 hover:underline font-bold">
            Regístrate aquí
          </Link>
        </p>
      </div>
    </div>
  )
}

export default Login
