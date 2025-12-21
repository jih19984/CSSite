import { ref } from 'vue'
import { getBookmarks, addBookmark, removeBookmark } from '@/services/bookmarkService'

export const useBookmarks = () => {
  const bookmarks = ref([])
  const isLoading = ref(false)
  const error = ref(null)

  /**
   * 북마크 목록 조회
   */
  const fetchBookmarks = async () => {
    isLoading.value = true
    error.value = null
    try {
      const data = await getBookmarks()
      bookmarks.value = data
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '북마크 목록을 불러오는데 실패했습니다'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  /**
   * 북마크 추가
   */
  const addToBookmarks = async (paperId) => {
    error.value = null
    try {
      const data = await addBookmark(paperId)
      // 목록에 추가
      bookmarks.value.unshift(data)
      return data
    } catch (err) {
      error.value = err.response?.data?.message || '북마크 추가에 실패했습니다'
      throw err
    }
  }

  /**
   * 북마크 삭제
   */
  const removeFromBookmarks = async (bookmarkId) => {
    error.value = null
    try {
      await removeBookmark(bookmarkId)
      // 목록에서 제거
      bookmarks.value = bookmarks.value.filter(b => b.id !== bookmarkId)
    } catch (err) {
      error.value = err.response?.data?.message || '북마크 삭제에 실패했습니다'
      throw err
    }
  }

  /**
   * 특정 논문이 북마크되어 있는지 확인
   */
  const isBookmarked = (paperId) => {
    return bookmarks.value.some(b => b.paper?.id === paperId || b.paper_id === paperId)
  }

  /**
   * 논문 ID로 북마크 찾기
   */
  const findBookmarkByPaperId = (paperId) => {
    return bookmarks.value.find(b => b.paper?.id === paperId || b.paper_id === paperId)
  }

  return {
    bookmarks,
    isLoading,
    error,
    fetchBookmarks,
    addToBookmarks,
    removeFromBookmarks,
    isBookmarked,
    findBookmarkByPaperId
  }
}
