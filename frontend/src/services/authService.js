import api from './api'

/**
 * 회원가입
 */
export const register = async (userData) => {
  try {
    const response = await api.post('/auth/register/', userData)
    // 회원가입 성공 시 토큰 저장 (자동 로그인)
    if (response.data.access) {
      localStorage.setItem('access_token', response.data.access)
      localStorage.setItem('refresh_token', response.data.refresh)
    }
    return response.data
  } catch (error) {
    console.error('Failed to register:', error)
    throw error
  }
}

/**
 * 로그인
 */
export const login = async (credentials) => {
  try {
    const response = await api.post('/auth/login/', credentials)
    if (response.data.access) {
      localStorage.setItem('access_token', response.data.access)
      localStorage.setItem('refresh_token', response.data.refresh)
    }
    return response.data
  } catch (error) {
    console.error('Failed to login:', error)
    throw error
  }
}

/**
 * 로그아웃
 */
export const logout = async () => {
  try {
    const refresh = localStorage.getItem('refresh_token')
    if (refresh) {
      await api.post('/auth/logout/', { refresh })
    }
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  } catch (error) {
    console.error('Failed to logout:', error)
    // 에러가 발생해도 로컬 토큰은 제거
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    throw error
  }
}

/**
 * 토큰 갱신
 */
export const refreshToken = async () => {
  try {
    const refresh = localStorage.getItem('refresh_token')
    const response = await api.post('/auth/token/refresh/', { refresh })
    if (response.data.access) {
      localStorage.setItem('access_token', response.data.access)
    }
    return response.data
  } catch (error) {
    console.error('Failed to refresh token:', error)
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    throw error
  }
}

/**
 * 내 정보 조회
 */
export const getMe = async () => {
  try {
    const response = await api.get('/auth/me/')
    return response.data
  } catch (error) {
    console.error('Failed to fetch user info:', error)
    throw error
  }
}

/**
 * Google OAuth 로그인
 */
export const googleAuth = async (token) => {
  try {
    const response = await api.post('/auth/google/', { token })
    if (response.data.access) {
      localStorage.setItem('access_token', response.data.access)
      localStorage.setItem('refresh_token', response.data.refresh)
    }
    return response.data
  } catch (error) {
    console.error('Failed to authenticate with Google:', error)
    throw error
  }
}

/**
 * 로그인 상태 확인
 */
export const isAuthenticated = () => {
  return !!localStorage.getItem('access_token')
}
