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

// Response interceptor for handling token refresh (simplified)
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true
      try {
        const refreshToken = localStorage.getItem('refresh_token')
        if (refreshToken) {
          // Use the api instance to ensure baseURL is used
          const { data } = await api.post('/auth/token/refresh/', {
            refresh: refreshToken
          })
          localStorage.setItem('access_token', data.access)
          api.defaults.headers.common['Authorization'] = `Bearer ${data.access}`
          
          // Update the original request header
          originalRequest.headers['Authorization'] = `Bearer ${data.access}`
          return api(originalRequest)
        }
      } catch (refreshError) {
        // Logout if refresh fails
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export default api
