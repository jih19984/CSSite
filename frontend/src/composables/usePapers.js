import { ref } from 'vue'
import * as paperService from '@/services/paperService'

export function usePapers() {
  const papers = ref([])
  const currentPaper = ref(null)
  const isLoading = ref(false)
  const error = ref(null)
  const pagination = ref({
    page: 1,
    totalPages: 1,
    totalCount: 0
  })

  const fetchPapers = async (params = {}) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await paperService.getPapers(params)
      papers.value = data.results || data
      
      if (data.count) {
        pagination.value = {
          page: params.page || 1,
          totalPages: Math.ceil(data.count / (params.page_size || 20)),
          totalCount: data.count
        }
      }
    } catch (err) {
      error.value = err.response?.data?.message || '논문 목록 조회 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const fetchPaperDetail = async (id) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await paperService.getPaperDetail(id)
      currentPaper.value = data
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '논문 상세 조회 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const fetchPaperSummary = async (id, level) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await paperService.getPaperSummary(id, level)
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '요약 조회 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  const recommendPapers = async (data) => {
    isLoading.value = true
    error.value = null
    try {
      const result = await paperService.recommendPapers(data)
      return result
    } catch (err) {
      error.value = err.response?.data?.message || '추천 실패'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  return {
    papers,
    currentPaper,
    isLoading,
    error,
    pagination,
    fetchPapers,
    fetchPaperDetail,
    fetchPaperSummary,
    recommendPapers
  }
}
