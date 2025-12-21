import { ref } from 'vue'
import * as videoService from '@/services/videoService'

export function useVideos() {
  const videos = ref([])
  const currentVideo = ref(null)
  const isLoading = ref(false)
  const error = ref(null)

  const fetchVideos = async (params = {}) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await videoService.getVideos(params)
      videos.value = data.results || data
    } catch (err) {
      error.value = err.response?.data?.message || '비디오 목록 조회 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const fetchVideoDetail = async (id) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await videoService.getVideoDetail(id)
      currentVideo.value = data
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '비디오 상세 조회 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const createVideo = async (videoData) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await videoService.createVideo(videoData)
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '비디오 등록 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const deleteVideo = async (id) => {
    isLoading.value = true
    error.value = null
    try {
      await videoService.deleteVideo(id)
      videos.value = videos.value.filter(v => v.id !== id)
    } catch (err) {
      error.value = err.response?.data?.message || '비디오 삭제 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const fetchVideoTranscript = async (id) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await videoService.getVideoTranscript(id)
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '자막 조회 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const fetchVideoSummary = async (id, level) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await videoService.getVideoSummary(id, level)
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '요약 조회 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  return {
    videos,
    currentVideo,
    isLoading,
    error,
    fetchVideos,
    fetchVideoDetail,
    createVideo,
    deleteVideo,
    fetchVideoTranscript,
    fetchVideoSummary
  }
}
