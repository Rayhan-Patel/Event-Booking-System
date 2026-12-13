
import { createContext, useContext, useState } from 'react'
import API from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const savedUser = localStorage.getItem('user')
    return savedUser ? JSON.parse(savedUser) : null
  })

  const [accessToken, setAccessToken] = useState(
    () => localStorage.getItem('access')
  )

  // Save authentication data
  const saveAuth = (data) => {
    const result = data?.data ?? data

    const access = result?.access
    const refresh = result?.refresh
    const userData = result?.user ?? null

    if (!access || !refresh) {
      console.error('Login response:', data)
      throw new Error(
        'Access or refresh token is missing in the login response.'
      )
    }

    localStorage.setItem('access', access)
    localStorage.setItem('refresh', refresh)

    if (userData) {
      localStorage.setItem('user', JSON.stringify(userData))
    }

    setAccessToken(access)
    setUser(userData)

    return userData
  }

  // Login
  const login = async (email, password) => {
    const response = await API.post('auth/login', {
      email,
      password,
    })

    saveAuth(response.data)

    return response.data
  }

  // Register
  const register = async (formData) => {
    const registrationData = {
      full_name: formData.full_name.trim(),
      email: formData.email.trim().toLowerCase(),
      password: formData.password,
      confirm_password: formData.confirm_password
    }
  
    await API.post('auth/register', registrationData)
  
    await login(registrationData.email, registrationData.password)
  }

  // Logout
  const logout = async () => {
    const refresh = localStorage.getItem('refresh')

    try {
      if (refresh) {
        await API.post(
          'auth/logout',
          { refresh }
        )
      }
    } catch (error) {
      console.error('Logout API error:', error)
    } finally {
      localStorage.removeItem('access')
      localStorage.removeItem('refresh')
      localStorage.removeItem('user')

      setAccessToken(null)
      setUser(null)
    }
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        accessToken,
        isAuthenticated: Boolean(accessToken),
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
