import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor for adding auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

// Response interceptor for handling token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry && !originalRequest.url.includes('/auth/token/refresh/')) {
      originalRequest._retry = true
      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (refreshToken) {
          // 리프레시 토큰으로 새로운 토큰 요청
          const { data } = await api.post('/auth/token/refresh/', {
            refresh: refreshToken
          })
          // 새로운 토큰 저장
          localStorage.setItem('access_token', data.access)
          localStorage.setItem('refresh_token', data.refresh)  // ROTATE_REFRESH_TOKENS 대응
          // 헤더 업데이트
          api.defaults.headers.common['Authorization'] = `Bearer ${data.access}`
          originalRequest.headers['Authorization'] = `Bearer ${data.access}`
          // 원래 요청 재시도
          return api(originalRequest)
        }
      } catch (refreshError) {
        // 리프레시 실패 시 로그아웃 (중복 방지)
        if (!sessionStorage.getItem('isRefreshing')) {
          sessionStorage.setItem('isRefreshing', 'true')
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          window.location.href = '/login'
        }
      }
    }
    return Promise.reject(error)
  }
)

export default api
