import api from './api'

export const login = async (credentials) => {
  const { data } = await api.post('/auth/login/', credentials)
  if (data.access) {
    localStorage.setItem('access_token', data.access)
    localStorage.setItem('refresh_token', data.refresh)
  }
  return data
}

export const register = async (userData) => {
  const { data } = await api.post('/auth/register/', userData)
  if (data.access) {
    localStorage.setItem('access_token', data.access)
    localStorage.setItem('refresh_token', data.refresh)
  }
  return data
}

export const logout = async () => {
  const refresh = localStorage.getItem('refresh_token')
  try {
    await api.post('/auth/logout/', { refresh })
  } finally {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }
}

export const getMe = async () => {
  const { data } = await api.get('/auth/me/')
  return data
}

export const googleAuth = async (token) => {
  const { data } = await api.post('/auth/google/', { token })
  if (data.access) {
    localStorage.setItem('access_token', data.access)
    localStorage.setItem('refresh_token', data.refresh)
  }
  return data
}

export const isAuthenticated = () => {
  return !!localStorage.getItem('access_token')
}
