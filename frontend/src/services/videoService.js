import api from './api'

export const getVideos = async (params) => {
  const { data } = await api.get('/videos/', { params })
  return data
}

export const getVideoDetail = async (id) => {
  const { data } = await api.get(`/videos/${id}/`)
  return data
}

// 추가: YouTube URL로 비디오 등록
export const createVideoFromUrl = async (url, language = 'en') => {
  const { data } = await api.post('/videos/', {
    url,
    language,
    extract_transcript: true
  })
  return data
}

// 추가: 비디오 요약 조회/생성
export const getVideoSummary = async (videoId, level = 'basic') => {
  const { data } = await api.get(`/videos/${videoId}/summary/`, {
    params: { level }
  })
  return data
}

// 추가: 비디오 기반 논문 추천
export const getRecommendedPapers = async (videoId, level = 'basic') => {
  const { data } = await api.get(`/videos/${videoId}/recommend_papers/`, {
    params: { level }
  })
  return data
}
