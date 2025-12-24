import api from './api'

export const getPapers = async (params) => {
  const { data } = await api.get('/papers/', { params })
  return data
}

export const getPaperDetail = async (id) => {
  const { data } = await api.get(`/papers/${id}/`)
  return data
}

export const getRecommendations = async (paperId) => {
  const { data } = await api.get(`/papers/${paperId}/recommendations/`)
  return data
}

export const getPaperSummary = async (id, level) => {
  const { data } = await api.get(`/papers/${id}/summary/`, {
    params: { level, use_full_text: true }
  })
  return data
}
