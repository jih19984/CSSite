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

export const getActivityHistory = async (limit = 20) => {
  const { data } = await api.get('/auth/activity-history/', {
    params: { limit }
  })
  return data
}

export const getActivityDetail = async (id) => {
  const { data } = await api.get(`/auth/activity-history/${id}/`)
  return data
}

export const deleteActivity = async (id) => {
  await api.delete(`/auth/activity-history/${id}/`)
}

export const getMyReviews = async () => {
  const { data } = await api.get('/auth/my-reviews/')
  return data
}
