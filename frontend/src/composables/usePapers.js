import { ref } from 'vue'
import * as paperService from '@/services/paperService'

export function usePapers() {
  const papers = ref([])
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
      papers.value = data.results || []
      if (data.count) {
        pagination.value = {
          page: params.page || 1,
          totalPages: Math.ceil(data.count / (params.page_size || 21)),
          totalCount: data.count
        }
      }
    } catch (err) {
      error.value = 'Failed to fetch papers'
      console.error(err)
    } finally {
      isLoading.value = false
    }
  }

  return {
    papers,
    isLoading,
    error,
    pagination,
    fetchPapers
  }
}
