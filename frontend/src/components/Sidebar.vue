<template>
  <aside class="sidebar">
    <!-- Brand Logo -->
    <div class="brand-logo" @click="router.push('/home')">
      CSSite
    </div>

    <!-- Navigation Menu -->
    <nav class="nav-menu">
      <button 
        class="nav-item" 
        :class="{ active: currentRoute === 'Home' }"
        @click="router.push('/home')"
      >
        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
          <circle cx="11" cy="11" r="8"></circle>
          <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
        </svg>
        <span>논문 검색</span>
      </button>
      
      <button 
        class="nav-item" 
        :class="{ active: currentRoute === 'Recommendation' }"
        @click="router.push('/recommendation')" 
      >
        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
        </svg>
        <span>논문 추천</span>
      </button>

      <button 
        class="nav-item" 
        :class="{ active: currentRoute === 'MyPage' }"
        @click="router.push('/mypage')"
      >
        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
          <circle cx="12" cy="7" r="4"></circle>
        </svg>
        <span>마이페이지</span>
      </button>
    </nav>

    <!-- Chat History List -->
    <!-- Chat History List -->
    <div class="history-section">
      <h3 class="section-title">최근 기록</h3>
      <div class="history-list">
        <div v-if="historyItems.length === 0" class="empty-history">
          기록이 없습니다.
        </div>
        <div 
          v-for="item in historyItems" 
          :key="item.id" 
          class="history-item" 
          @click="goToHistory(item)"
          :title="item.content_title"
        >
          <div class="history-item-content">
            <span class="history-icon" v-if="item.activity_type === 'recommendation_session'">📋</span>
            <span class="history-icon" v-else>
              {{ item.content_type_name === 'paper' ? '📄' : (item.content_type_name === 'video' ? '📺' : '📁') }}
            </span>
            <div class="history-content">
              <span class="history-text">{{ item.content_title || '제목 없음' }}</span>
              <!-- <span v-if="item.content_info?.title" class="history-subtext">{{ item.activity_type_display }}</span> -->
            </div>
          </div>
          <button 
            class="delete-btn" 
            @click.stop="handleDelete(item.id)"
            title="기록 삭제"
          >
            ×
          </button>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { getActivityHistory, isAuthenticated, deleteActivity } from '@/services/authService'

const router = useRouter()
const route = useRoute()

const currentRoute = computed(() => route.name)

const historyItems = ref([])

const fetchHistory = async () => {
  if (!isAuthenticated()) {
    historyItems.value = []
    return
  }
  
  try {
    const data = await getActivityHistory(10) // 최근 10개만 조회
    historyItems.value = data
  } catch (error) {
    console.error('Failed to fetch activity history:', error)
  }
}

const handleDelete = async (id) => {
  if (!confirm('이 기록을 삭제하시겠습니까?')) return;
  
  try {
    await deleteActivity(id);
    await fetchHistory();
  } catch (error) {
    console.error('Failed to delete history item:', error);
    alert('삭제에 실패했습니다.');
  }
}

const goToHistory = (item) => {
  // 모든 항목을 히스토리 디테일 페이지로 이동시킴 (통일성 및 '추천 세션'과의 일관성)
  // 단, 단순 논문 조회(paper_viewed)의 경우 논문 상세로 갈 수도 있지만,
  // 현재 요구사항(세션 기반 UI)에 맞춰 히스토리 ID로 이동하는 것이 안전함.
  // 또는 Paper인 경우만 예외적으로 PaperDetail로 보냄.
  
  if (item.content_type_name === 'paper' && item.object_id && item.activity_type === 'paper_viewed') {
    router.push(`/paper/${item.object_id}`)
    return;
  }
  
  // 그 외(추천 세션, 비디오 등록 등)는 모두 히스토리 상세로 이동
  if (item.id) {
    router.push(`/history/${item.id}`)
  }
}

onMounted(() => {
  fetchHistory()
  window.addEventListener('activity_updated', fetchHistory)
  window.addEventListener('recent_history_updated', fetchHistory) // Legacy compatibility
})

onUnmounted(() => {
  window.removeEventListener('activity_updated', fetchHistory)
  window.removeEventListener('recent_history_updated', fetchHistory)
})
</script>

<style scoped>
.sidebar {
  width: 12px; /* Almost invisible */
  height: 100vh;
  background-color: #f8f9fa; /* Or transparent? Let's keep a subtle strip */
  border-right: 1px solid #e9ecef;
  display: flex;
  flex-direction: column;
  padding: 1.5rem 0.5rem;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
  overflow: hidden;
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1), box-shadow 0.3s, background-color 0.3s;
}

.sidebar:hover {
  width: 260px;
  background-color: #f8f9fa;
  box-shadow: 4px 0 24px rgba(0,0,0,0.1);
  padding: 1.5rem;
}

/* Brand Logo */
.brand-logo {
  font-size: 1.25rem;
  font-weight: 800;
  color: #2c3e50;
  margin-bottom: 2rem;
  cursor: pointer;
  padding-left: 0.5rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: clip;
  height: 30px;
  opacity: 0; /* Hidden when collapsed */
  transition: opacity 0.2s;
}

.sidebar:hover .brand-logo {
  opacity: 1;
}

.nav-menu {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 2rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #e9ecef;
  opacity: 0; /* Hidden when collapsed */
  transition: opacity 0.2s;
}

.sidebar:hover .nav-menu {
  opacity: 1;
}

.nav-item {
  width: 100%;
  padding: 0.8rem;
  border-radius: 8px;
  border: none;
  background: transparent;
  color: #495057;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 1rem;
  transition: all 0.2s;
  font-size: 0.95rem;
  font-weight: 500;
  white-space: nowrap;
  justify-content: flex-start;
}

.nav-item svg {
  min-width: 24px;
  width: 24px;
  height: 24px;
}

/* Hide text when not hovered */
/* Hide text when not hovered */
.nav-item span, 
.section-title, 
.history-list,
.history-item .delete-btn {
  opacity: 0;
  transition: opacity 0.2s ease;
  pointer-events: none;
}

.sidebar:hover .nav-item span, 
.sidebar:hover .section-title, 
.sidebar:hover .history-list {
  opacity: 1;
  pointer-events: auto;
}

/* Actually if width is 12px, icons (24px) will be cut off or look bad. Better to hide icons too?
   The user said "almost invisible". So lets hide EVERYTHING inside sidebar when collapsed.
*/

.sidebar > * {
  opacity: 0;
  transition: opacity 0.2s;
}

.sidebar:hover > * {
  opacity: 1;
}

/* Exception for the sidebar itself background/border */


/* Specific adjustments for collapsed state centering */
.sidebar:not(:hover) .nav-item {
  justify-content: center;
}
.sidebar:not(:hover) .history-item {
  justify-content: center;
  padding: 0.8rem 0;
}
.sidebar:not(:hover) .history-item-content {
  justify-content: center;
  width: 100%;
  flex: none;
}
.sidebar:not(:hover) .brand-logo {
  text-align: center;
  padding-left: 0;
  font-size: 1rem;
}

.nav-item:hover {
  background-color: #e9ecef;
  color: #2c3e50;
}

.nav-item.active {
  background-color: #e6f4ea;
  color: #1e7e34;
  font-weight: 600;
}

.section-title {
  font-size: 0.75rem;
  text-transform: uppercase;
  color: #adb5bd;
  font-weight: 600;
  margin-bottom: 0.75rem;
  padding-left: 0.5rem;
  white-space: nowrap;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  overflow-y: auto;
  overflow-x: hidden;
}

.history-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem;
  border-radius: 8px;
  cursor: pointer;
  transition: background-color 0.2s;
  text-decoration: none;
  color: inherit;
}

.history-item:hover {
  background-color: #f1f3f5;
}

.history-item-content {
  display: flex;
  align-items: center;
  gap: 1rem;
  flex: 1;
  overflow: hidden;
}

.history-icon {
  font-size: 1.2rem;
  min-width: 24px;
  text-align: center;
}

.history-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
}

.history-content {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  flex: 1;
}

.delete-btn {
  opacity: 0; /* Hidden by default */
  background: none;
  border: none;
  color: #adb5bd;
  font-size: 1.2rem;
  line-height: 1;
  padding: 0 0.25rem;
  cursor: pointer;
  transition: all 0.2s;
}

.sidebar:hover .history-item:hover .delete-btn {
  opacity: 1; /* Show only when sidebar AND item are hovered */
  pointer-events: auto;
}

.delete-btn:hover {
  color: #fa5252;
  transform: scale(1.1);
}
</style>
