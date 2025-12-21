<template>
  <div class="profile-page">
    <div class="container">
      <div class="profile-card sketch-box">
        <h1 class="sketch-underline">MY PROFILE</h1>
        
        <div v-if="isLoading" class="loading">
          <div class="spinner"></div>
          <p>로딩 중...</p>
        </div>
        
        <div v-else-if="user" class="profile-content">
          <div class="profile-info">
            <div class="profile-item">
              <label>이름</label>
              <p>{{ user.name }}</p>
            </div>
            <div class="profile-item">
              <label>이메일</label>
              <p>{{ user.email }}</p>
            </div>
            <div class="profile-item">
              <label>가입일</label>
              <p>{{ formatDate(user.created_at) }}</p>
            </div>
          </div>

          <!-- 탭 네비게이션 -->
          <div class="tabs">
            <button 
              :class="['tab-btn sketch-btn', { active: activeTab === 'bookmarks' }]"
              @click="activeTab = 'bookmarks'"
            >
              ⭐ 북마크
            </button>
            <button 
              :class="['tab-btn sketch-btn', { active: activeTab === 'reviews' }]"
              @click="activeTab = 'reviews'"
            >
              ✍️ 내 리뷰
            </button>
          </div>

          <!-- 북마크 섹션 -->
          <div v-show="activeTab === 'bookmarks'" class="tab-content">
            <div v-if="bookmarksLoading" class="loading">
              <div class="spinner"></div>
              <p>북마크를 불러오는 중...</p>
            </div>

            <div v-else-if="bookmarks.length === 0" class="empty-state sketch-box">
              <span class="icon">📚</span>
              <h3>북마크가 없습니다</h3>
              <p>관심있는 논문을 북마크에 추가해보세요!</p>
            </div>

            <div v-else class="bookmarks-grid">
              <div v-for="bookmark in bookmarks" :key="bookmark.id" class="bookmark-card sketch-box">
                <div class="bookmark-content" @click="goToPaper(bookmark.paper.id)">
                  <h3>{{ bookmark.paper.title }}</h3>
                  <p class="authors">{{ bookmark.paper.authors }}</p>
                  <div class="meta">
                    <span class="category-badge">{{ bookmark.paper.category?.name || bookmark.paper.category }}</span>
                    <span class="date">{{ formatDate(bookmark.created_at) }}</span>
                  </div>
                </div>
                <button @click.stop="handleRemoveBookmark(bookmark.id)" class="remove-btn" title="북마크 삭제">
                  ✕
                </button>
              </div>
            </div>

            <div v-if="bookmarkError" class="error-message">{{ bookmarkError }}</div>
          </div>

          <!-- 리뷰 섹션 -->
          <div v-show="activeTab === 'reviews'" class="tab-content">
            <div class="coming-soon sketch-box">
              <span class="icon">🚧</span>
              <h3>리뷰 기능</h3>
              <p>리뷰 기능은 백엔드 API 구현 후 사용 가능합니다</p>
              <small>API: GET/POST/PATCH/DELETE /api/reviews/</small>
            </div>
          </div>
          
          <button @click="handleLogout" class="sketch-btn logout-btn">
            로그아웃 →
          </button>
        </div>
        
        <div v-if="error" class="error-message">{{ error }}</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import { useBookmarks } from '@/composables/useBookmarks'

const router = useRouter()
const { user, isLoading, error, fetchUser, logoutUser } = useAuth()
const { 
  bookmarks, 
  isLoading: bookmarksLoading, 
  error: bookmarkError,
  fetchBookmarks, 
  removeFromBookmarks 
} = useBookmarks()

const activeTab = ref('bookmarks')

onMounted(async () => {
  await fetchUser()
  if (user.value) {
    await fetchBookmarks()
  }
})

// 탭 변경 시 데이터 리로드
watch(activeTab, async (newTab) => {
  if (newTab === 'bookmarks' && bookmarks.value.length === 0) {
    await fetchBookmarks()
  }
})

const handleRemoveBookmark = async (bookmarkId) => {
  if (!confirm('정말 이 북마크를 삭제하시겠습니까?')) return
  
  try {
    await removeFromBookmarks(bookmarkId)
  } catch (err) {
    console.error('북마크 삭제 실패:', err)
  }
}

const goToPaper = (paperId) => {
  router.push({ name: 'PaperDetail', params: { id: paperId } })
}

const handleLogout = async () => {
  try {
    await logoutUser()
    router.push({ name: 'Landing' })
  } catch (err) {
    // error는 composable에서 처리
  }
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}
</script>

<style scoped>
.profile-page {
  padding: 4rem 2rem;
  min-height: 100vh;
  background: #fafafa;
}

.container {
  max-width: 800px;
  margin: 0 auto;
}

.profile-card {
  background: white;
  padding: 2.5rem;
}

.profile-card h1 {
  text-align: center;
  margin-bottom: 2rem;
  color: var(--ink-color);
  font-size: 2.5rem;
}

.loading {
  text-align: center;
  padding: 3rem;
}

.spinner {
  width: 40px;
  height: 40px;
  margin: 0 auto 1rem;
  border: 4px solid var(--bg-secondary);
  border-top-color: var(--ink-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.profile-content {
  display: flex;
  flex-direction: column;
  gap: 2rem;
}

.profile-info {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
  padding: 1.5rem;
  background: var(--bg-secondary);
  border: 2px solid var(--ink-color);
  border-radius: 15px 225px 15px 255px / 255px 15px 225px 15px;
}

.profile-item label {
  display: block;
  font-weight: 600;
  color: var(--ink-light);
  margin-bottom: 0.5rem;
  font-size: 1rem;
}

.profile-item p {
  color: var(--ink-color);
  font-size: 1.2rem;
  font-weight: 600;
}

.tabs {
  display: flex;
  gap: 1rem;
  justify-content: center;
}

.tab-btn {
  flex: 1;
  max-width: 200px;
  font-size: 1.1rem;
}

.tab-btn.active {
  background: var(--accent-color);
  color: white;
  border-color: var(--accent-color);
}

.tab-content {
  min-height: 200px;
}

.coming-soon,
.empty-state {
  text-align: center;
  padding: 3rem 2rem;
  background: #fff9e6;
  border-color: #ffc107;
}

.empty-state {
  background: #f0f7ff;
  border-color: var(--accent-color);
}

.coming-soon .icon,
.empty-state .icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 1rem;
}

.coming-soon h3,
.empty-state h3 {
  margin-bottom: 0.5rem;
  color: var(--ink-color);
}

.coming-soon p,
.empty-state p {
  color: var(--ink-light);
  margin-bottom: 0.5rem;
}

.coming-soon small {
  color: #856404;
  font-family: 'Courier New', monospace;
}

/* 북마크 그리드 */
.bookmarks-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.bookmark-card {
  position: relative;
  padding: 1.5rem;
  background: white;
  cursor: pointer;
  transition: transform 0.2s;
}

.bookmark-card:hover {
  transform: translateY(-2px);
}

.bookmark-content h3 {
  font-size: 1.2rem;
  color: var(--ink-color);
  margin-bottom: 0.8rem;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.bookmark-content .authors {
  font-size: 0.9rem;
  color: var(--ink-light);
  margin-bottom: 1rem;
  display: -webkit-box;
  -webkit-line-clamp: 1;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.bookmark-content .meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.85rem;
}

.category-badge {
  background: var(--accent-color);
  color: white;
  padding: 0.3rem 0.8rem;
  border-radius: 10px 3px 10px 3px / 3px 10px 3px 10px;
  font-weight: 600;
  font-size: 0.8rem;
}

.bookmark-content .date {
  color: var(--ink-light);
}

.remove-btn {
  position: absolute;
  top: 0.8rem;
  right: 0.8rem;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  background: #ff6b6b;
  color: white;
  border: 2px solid var(--ink-color);
  font-size: 1.2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.remove-btn:hover {
  background: #ff5252;
  transform: scale(1.1);
}

.logout-btn {
  width: 100%;
  background: #ff6b6b;
  color: white;
  border-color: #ff6b6b;
  font-size: 1.2rem;
}

.logout-btn:hover {
  background: #ff5252;
  border-color: #ff5252;
}

.error-message {
  margin-top: 1rem;
  padding: 1rem;
  background: #ffe5e5;
  border: 2px solid #ff4444;
  border-radius: 15px 5px 15px 5px / 5px 15px 5px 15px;
  color: #cc0000;
  text-align: center;
}
</style>
