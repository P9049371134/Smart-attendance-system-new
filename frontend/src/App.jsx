import React, { useState, useEffect } from 'react'
import { auth } from './firebaseConfig'
import { onAuthStateChanged } from 'firebase/auth'
import { api, setAuth } from './api'
import Login from './pages/Login'
import EnhancedStudentDashboard from './pages/EnhancedStudentDashboard'
import EnhancedTeacherDashboard from './pages/EnhancedTeacherDashboard'
import ComprehensiveAdminDashboard from './pages/ComprehensiveAdminDashboard'
import AIStudentAnalytics from './pages/AIStudentAnalytics'

export default function App() {
  const [user, setUser] = useState(null)
  const [me, setMe] = useState(null) // User data from our backend
  const [loading, setLoading] = useState(true)
  const [currentPage, setCurrentPage] = useState('main') // Add page routing

  useEffect(() => {
    // Check URL for routing
    const path = window.location.pathname
    if (path === '/ai-analytics') {
      setCurrentPage('ai-analytics')
    } else {
      setCurrentPage('main')
    }
    
    const unsubscribe = onAuthStateChanged(auth, async (firebaseUser) => {
      if (firebaseUser) {
        try {
          // Get Firebase ID token
          const token = await firebaseUser.getIdToken()
          setAuth(token)
          setUser(firebaseUser)
          
          // Try to get user data from our backend
          await fetchUserData(firebaseUser.email)
        } catch (error) {
          console.error('Error setting up user:', error)
          // If user doesn't exist in our system, we might need to create them
          await handleUserRegistration(firebaseUser)
        }
      } else {
        setUser(null)
        setMe(null)
        setAuth(null)
      }
      setLoading(false)
    })

    return () => unsubscribe()
  }, [])

  async function fetchUserData(email) {
    try {
      const { data } = await api.get(`/users/email/${email}`)
      setMe(data)
    } catch (error) {
      if (error.response?.status === 404) {
        // User doesn't exist in our system, need to create
        throw new Error('User not found in system')
      }
      throw error
    }
  }

  async function handleUserRegistration(firebaseUser) {
    try {
      // Create user in our system
      const userData = {
        name: firebaseUser.displayName || firebaseUser.email.split('@')[0],
        email: firebaseUser.email,
        role: 'student' // Default role, can be changed later
      }
      
      const { data } = await api.post('/users', userData)
      setMe(data)
    } catch (error) {
      console.error('Error creating user in system:', error)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    )
  }

  if (!user || !me) {
    return <Login />
  }

  // Route to AI Analytics if requested
  if (currentPage === 'ai-analytics') {
    return <AIStudentAnalytics me={me} />
  }

  if (me.role === 'student') {
    return <EnhancedStudentDashboard me={me} />
  }
  
  if (me.role === 'admin') {
    return <ComprehensiveAdminDashboard me={me} />
  }
  
  return <EnhancedTeacherDashboard me={me} />
}