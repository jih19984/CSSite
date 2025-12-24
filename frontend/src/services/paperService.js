import api from './api'

export const getPapers = async (params) => {
  const { data } = await api.get('/papers/', { params })
  return data
}

export const getPaperDetail = async (id) => {
  const { data } = await api.get(`/papers/${id}/`)
  return data
}

export const getRecommendations = async (id, params) => {
  const { data } = await api.get(`/papers/${id}/recommendations/`, { params })
  return data
}

export const getPaperSummary = async (id, level, useFullText = false) => {
  const { data } = await api.get(`/papers/${id}/summary/`, {
    params: { level, use_full_text: true }
  })
  return data
}

export const toggleBookmark = async (id) => {
  const { data } = await api.post(`/papers/${id}/bookmark/`)
  return data
}

export const getBookmarkedPapers = async () => {
  const { data } = await api.get('/papers/bookmarks/')
  return data
}

export const getRelatedPapers = async (id) => {
  const { data } = await api.get(`/papers/${id}/recommendations/`, {
    params: {
      limit: 5
    }
  })
  return data
}

export const getReviews = async (id) => {
  const { data } = await api.get(`/papers/${id}/reviews/`)
  return data
}

export const createReview = async (id, reviewData) => {
  const { data } = await api.post(`/papers/${id}/reviews/create/`, reviewData)
  return data
}

export const updateReview = async (paperId, reviewId, reviewData) => {
  const { data } = await api.patch(`/papers/${paperId}/reviews/${reviewId}/update/`, reviewData)
  return data
}

export const deleteReview = async (paperId, reviewId) => {
  await api.delete(`/papers/${paperId}/reviews/${reviewId}/delete/`)
}

