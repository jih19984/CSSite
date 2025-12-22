import api from './api'

export const getVideos = async (params) => {
  const { data } = await api.get('/videos/', { params })
  return data
}

export const getVideoDetail = async (id) => {
  const { data } = await api.get(`/videos/${id}/`)
  return data
}
