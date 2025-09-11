import React, { useState } from 'react'
import { auth } from '../firebaseConfig'
import { signInWithEmailAndPassword } from 'firebase/auth'

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleLogin = async (e) => {
    e.preventDefault()
    if (!email || !password) {
      setError('Please enter both email and password')
      return
    }

    setLoading(true)
    setError('')
    
    try {
      await signInWithEmailAndPassword(auth, email, password)
      // App.jsx will handle the redirect based on user role
    } catch (error) {
      console.error('Login error:', error)
      setError(error.message || 'Failed to login')
    } finally {
      setLoading(false)
    }
  }

  // Demo login functions for testing
  const handleDemoLogin = async (role) => {
    setLoading(true)
    setError('')
    
    const demoCredentials = {
      admin: { email: 'admin@test.com', password: 'password123' },
      teacher: { email: 'teacher@test.com', password: 'password123' },
      student: { email: 'dandekarhimanshu2006@gmail.com', password: 'password123' }
    }
    
    const { email: demoEmail, password: demoPassword } = demoCredentials[role]
    
    try {
      await signInWithEmailAndPassword(auth, demoEmail, demoPassword)
    } catch (error) {
      setError(`Demo ${role} login failed: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-900 via-blue-800 to-purple-900 flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="text-6xl mb-4">🏫</div>
          <h1 className="text-3xl font-bold text-white mb-2">
            Smart Attendance System
          </h1>
          <p className="text-blue-200">
            Secure Login for Students, Teachers & Admins
          </p>
        </div>

        {/* Login Form */}
        <div className="bg-white rounded-xl shadow-2xl p-8">
          <form onSubmit={handleLogin} className="space-y-6">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                📧 Email Address
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                placeholder="Enter your email"
                disabled={loading}
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                🔒 Password
              </label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all"
                placeholder="Enter your password"
                disabled={loading}
              />
            </div>

            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-3">
                <p className="text-red-700 text-sm">❌ {error}</p>
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full bg-blue-600 text-white py-3 px-4 rounded-lg hover:bg-blue-700 focus:ring-2 focus:ring-blue-500 font-medium transition-all disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <div className="flex items-center justify-center">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white mr-2"></div>
                  Signing in...
                </div>
              ) : (
                '🔑 Sign In'
              )}
            </button>
          </form>

          {/* Demo Login Buttons */}
          <div className="mt-8 pt-6 border-t border-gray-200">
            <p className="text-center text-sm text-gray-600 mb-4">
              🧪 Demo Login (For Testing)
            </p>
            <div className="grid grid-cols-1 gap-3">
              <button
                onClick={() => handleDemoLogin('admin')}
                disabled={loading}
                className="w-full bg-red-600 text-white py-2 px-4 rounded-lg hover:bg-red-700 transition-all text-sm disabled:opacity-50"
              >
                👨‍💼 Login as Admin
              </button>
              <button
                onClick={() => handleDemoLogin('teacher')}
                disabled={loading}
                className="w-full bg-green-600 text-white py-2 px-4 rounded-lg hover:bg-green-700 transition-all text-sm disabled:opacity-50"
              >
                👨‍🏫 Login as Teacher
              </button>
              <button
                onClick={() => handleDemoLogin('student')}
                disabled={loading}
                className="w-full bg-purple-600 text-white py-2 px-4 rounded-lg hover:bg-purple-700 transition-all text-sm disabled:opacity-50"
              >
                👨‍🎓 Login as Student (Himanshu)
              </button>
            </div>
          </div>

          {/* Additional Options */}
          <div className="mt-6 text-center">
            <button className="text-blue-600 hover:text-blue-800 text-sm">
              🔄 Forgot Password?
            </button>
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-6">
          <p className="text-blue-200 text-sm">
            🔐 Secure authentication with role-based access
          </p>
        </div>
      </div>
    </div>
  )
}