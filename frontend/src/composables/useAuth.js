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
      error.value = err.response?.data?.message || '로그인에 실패했습니다'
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
      // 회원가입 성공 시 자동으로 사용자 정보 설정
      user.value = data.user
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '회원가입에 실패했습니다'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const logoutUser = async () => {
    isLoading.value = true
    error.value = null
    try {
      await authService.logout()
      user.value = null
    } catch (err) {
      error.value = err.response?.data?.message || '로그아웃에 실패했습니다'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const fetchUser = async () => {
    if (!authService.isAuthenticated()) {
      user.value = null
      return
    }

    isLoading.value = true
    error.value = null
    try {
      const data = await authService.getMe()
      user.value = data
    } catch (err) {
      error.value = err.response?.data?.message || '사용자 정보 조회 실패'
      user.value = null
    } finally {
      isLoading.value = false
    }
  }

  const googleLogin = async (credential) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await authService.googleAuth(credential)
      user.value = data.user
      return data
    } catch (err) {
      error.value = err.response?.data?.message || 'Google 로그인 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  return {
    user,
    isAuthenticated,
    isLoading,
    error,
    loginUser,
    registerUser,
    logoutUser,
    fetchUser,
    googleLogin
  }
}
