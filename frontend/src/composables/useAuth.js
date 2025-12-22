import { ref, computed } from 'vue'
import * as authService from '@/services/authService'

const user = ref(null)
const isLoading = ref(false)
const error = ref(null)

export function useAuth() {
  const isAuthenticated = computed(() => !!user.value)

  const loginUser = async (credentials) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await authService.login(credentials)
      user.value = data.user
      return data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Login failed'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const registerUser = async (userData) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await authService.register(userData)
      user.value = data.user
      return data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Registration failed'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const googleLogin = async (token) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await authService.googleAuth(token)
      user.value = data.user
      return data
    } catch (err) {
      error.value = 'Google login failed'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const logoutUser = async () => {
    try {
      await authService.logout()
      user.value = null
    } catch (err) {
      console.error(err)
    }
  }

  return {
    user,
    isAuthenticated,
    isLoading,
    error,
    loginUser,
    registerUser,
    googleLogin,
    logoutUser
  }
}
