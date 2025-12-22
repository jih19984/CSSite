import api from './api'

// Placeholder service for bookmarks
export const getBookmarks = async () => {
  // const { data } = await api.get('/bookmarks/')
  // return data
  return []
}

export const addBookmark = async (paperId) => {
  // const { data } = await api.post('/bookmarks/', { paper_id: paperId })
  // return data
  return { success: true }
}

export const removeBookmark = async (bookmarkId) => {
  // await api.delete(`/bookmarks/${bookmarkId}/`)
  return { success: true }
}
