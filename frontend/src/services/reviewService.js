import api from './api'

/**
 * 리뷰 목록 조회 (백엔드 API 구현 필요)
 */
export const getReviews = async (params = {}) => {
  try {
    const response = await api.get('/reviews/', { params })
    return response.data
  } catch (error) {
    console.error('Failed to fetch reviews:', error)
    throw error
  }
}

/**
 * 리뷰 작성
 */
export const createReview = async (data) => {
  try {
    const response = await api.post('/reviews/', data)
    return response.data
  } catch (error) {
    console.error('Failed to create review:', error)
    throw error
  }
}

/**
 * 리뷰 수정
 */
export const updateReview = async (reviewId, data) => {
  try {
    const response = await api.patch(`/reviews/${reviewId}/`, data)
    return response.data
  } catch (error) {
    console.error('Failed to update review:', error)
    throw error
  }
}

/**
 * 리뷰 삭제
 */
export const deleteReview = async (reviewId) => {
  try {
    const response = await api.delete(`/reviews/${reviewId}/`)
    return response.data
  } catch (error) {
    console.error('Failed to delete review:', error)
    throw error
  }
}
