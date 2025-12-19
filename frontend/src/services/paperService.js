import api from './api'

/**
 * 논문 목록 조회
 * @param {Object} params - 쿼리 파라미터
 * @param {number} params.page - 페이지 번호
 * @param {string} params.category - 카테고리 필터 (예: cs.AI)
 * @param {string} params.topic - 토픽 필터
 * @param {string} params.search - 검색어
 * @param {string} params.ordering - 정렬 기준 (-published_at, -created_at)
 */
export const getPapers = async (params = {}) => {
  try {
    const response = await api.get('/papers/', { params })
    return response.data
  } catch (error) {
    console.error('Failed to fetch papers:', error)
    throw error
  }
}

/**
 * 논문 상세 조회
 * @param {number} id - 논문 ID
 */
export const getPaperDetail = async (id) => {
  try {
    const response = await api.get(`/papers/${id}/`)
    return response.data
  } catch (error) {
    console.error(`Failed to fetch paper ${id}:`, error)
    throw error
  }
}

/**
 * 논문 난이도별 요약 조회
 * @param {number} id - 논문 ID
 * @param {string} level - 난이도 (basic, intermediate, advanced)
 */
export const getPaperSummary = async (id, level) => {
  try {
    const response = await api.get(`/papers/${id}/summary/`, {
      params: { level }
    })
    return response.data
  } catch (error) {
    console.error(`Failed to fetch paper summary:`, error)
    throw error
  }
}

/**
 * 논문 추천 (구현 예정 - 백엔드 API 대기)
 * @param {Object} data
 * @param {string} data.youtube_url - YouTube URL
 * @param {string} data.pdf_file - Base64 encoded PDF
 */
export const recommendPapers = async (data) => {
  try {
    const response = await api.post('/recommend/', data)
    return response.data
  } catch (error) {
    console.error('Failed to get recommendations:', error)
    throw error
  }
}

// 이전 함수 호환성 유지
export const fetchRecommendedPapers = recommendPapers
