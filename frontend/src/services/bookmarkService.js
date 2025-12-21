import api from './api'

/**
 * 북마크 목록 조회 (백엔드 API 구현 필요)
 */
export const getBookmarks = async () => {
  try {
    const response = await api.get('/bookmarks/')
    return response.data
  } catch (error) {
    console.error('Failed to fetch bookmarks:', error)
    throw error
  }
}

/**
 * 북마크 추가
 */
export const addBookmark = async (paperId) => {
  try {
    const response = await api.post('/bookmarks/', { paper_id: paperId })
    return response.data
  } catch (error) {
    console.error('Failed to add bookmark:', error)
    throw error
  }
}

/**
 * 북마크 삭제
 */
export const removeBookmark = async (bookmarkId) => {
  try {
    const response = await api.delete(`/bookmarks/${bookmarkId}/`)
    return response.data
  } catch (error) {
    console.error('Failed to remove bookmark:', error)
    throw error
  }
}
