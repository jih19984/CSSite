import api from './api'

/**
 * 비디오 목록 조회
 */
export const getVideos = async (params = {}) => {
  try {
    const response = await api.get('/videos/', { params })
    return response.data
  } catch (error) {
    console.error('Failed to fetch videos:', error)
    throw error
  }
}

/**
 * 비디오 상세 조회
 */
export const getVideoDetail = async (id) => {
  try {
    const response = await api.get(`/videos/${id}/`)
    return response.data
  } catch (error) {
    console.error(`Failed to fetch video ${id}:`, error)
    throw error
  }
}

/**
 * YouTube URL로 비디오 등록
 */
export const createVideo = async (data) => {
  try {
    const response = await api.post('/videos/', data)
    return response.data
  } catch (error) {
    console.error('Failed to create video:', error)
    throw error
  }
}

/**
 * 비디오 삭제
 */
export const deleteVideo = async (id) => {
  try {
    const response = await api.delete(`/videos/${id}/`)
    return response.data
  } catch (error) {
    console.error(`Failed to delete video ${id}:`, error)
    throw error
  }
}

/**
 * 비디오 자막 조회
 */
export const getVideoTranscript = async (id) => {
  try {
    const response = await api.get(`/videos/${id}/transcript/`)
    return response.data
  } catch (error) {
    console.error(`Failed to fetch transcript for video ${id}:`, error)
    throw error
  }
}

/**
 * 비디오 난이도별 요약 조회
 */
export const getVideoSummary = async (id, level) => {
  try {
    const response = await api.get(`/videos/${id}/summary/`, {
      params: { level }
    })
    return response.data
  } catch (error) {
    console.error(`Failed to fetch video summary:`, error)
    throw error
  }
}
