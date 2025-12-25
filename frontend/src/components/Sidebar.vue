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
        :class="{ active: currentRoute === 'Recommendation' || currentRoute === 'RecommendationCenter' }"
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

    <!-- History List -->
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
            <span class="history-indicator"></span>
            <div class="history-content">
              <span class="history-text">{{ item.content_title || '제목 없음' }}</span>
            </div>
          </div>
          <button 
            class="delete-btn" 
            @click.stop="handleDelete(item.id)"
            title="기록 삭제"
          >
            <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2.5" fill="none">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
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
    const data = await getActivityHistory(10)
    historyItems.value = data
  } catch (error) {
    console.error('Failed to fetch activity history:', error)
  }
}

const handleDelete = async (id) => {
  try {
    await deleteActivity(id);
    await fetchHistory();
  } catch (error) {
    console.error('Failed to delete history item:', error);
  }
}

const goToHistory = (item) => {
  if (item.content_type_name === 'paper' && item.object_id && item.activity_type === 'paper_viewed') {
    router.push(`/paper/${item.object_id}`)
    return;
  }
  if (item.id) {
    router.push(`/history/${item.id}`)
  }
}

onMounted(() => {
  fetchHistory()
  window.addEventListener('activity_updated', fetchHistory)
  window.addEventListener('recent_history_updated', fetchHistory)
})

onUnmounted(() => {
  window.removeEventListener('activity_updated', fetchHistory)
  window.removeEventListener('recent_history_updated', fetchHistory)
})
</script>

<style scoped>
.sidebar {
  width: 280px;
  height: 100vh;
  background-color: #ffffff;
  border-right: 1px solid #f1f5f9;
  display: flex;
  flex-direction: column;
  padding: 2rem 1.5rem;
  position: sticky;
  top: 0;
  flex-shrink: 0;
  z-index: 100;
  overflow: hidden;
  box-shadow: 10px 0 30px rgba(0,0,0,0.02);
}

.brand-logo {
  font-size: 1.75rem;
  font-weight: 900;
  margin-bottom: 3rem;
  cursor: pointer;
  padding-left: 0.5rem;
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  letter-spacing: -1px;
}

.nav-menu {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 3rem;
  padding-bottom: 2rem;
  border-bottom: 1px solid #f1f5f9;
}

.nav-item {
  width: 100%;
  padding: 0.9rem 1.25rem;
  border-radius: 14px;
  border: none;
  background: transparent;
  color: #64748b;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 1.25rem;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  font-size: 1rem;
  font-weight: 600;
}

.nav-item svg {
  min-width: 20px;
  width: 20px;
  height: 20px;
  stroke: #94a3b8;
  transition: stroke 0.3s;
}

.nav-item:hover {
  background-color: #f8fafc;
  color: #1e293b;
}

.nav-item:hover svg {
  stroke: #1e293b;
}

.nav-item.active {
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  color: #ffffff;
  box-shadow: 0 10px 20px -5px rgba(58, 123, 213, 0.3);
}

.nav-item.active svg {
  stroke: #ffffff;
}

.history-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.section-title {
  font-size: 0.8rem;
  text-transform: uppercase;
  color: #94a3b8;
  font-weight: 700;
  margin-bottom: 1.25rem;
  padding-left: 0.5rem;
  letter-spacing: 0.05em;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  overflow-y: auto;
  padding-right: 0.25rem;
}

.history-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.85rem 1rem;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  color: #475569;
}

.history-item:hover {
  background-color: #f8fafc;
  color: #1e293b;
}

.history-item-content {
  display: flex;
  align-items: center;
  gap: 0.85rem;
  flex: 1;
  overflow: hidden;
}

.history-indicator {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background-color: #cbd5e1;
  flex-shrink: 0;
}

.history-item:hover .history-indicator {
  background-color: #3a7bd5;
}

.history-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
  font-size: 0.95rem;
}

.history-content {
  display: flex;
  flex-direction: column;
  overflow: hidden;
  flex: 1;
}

.empty-history {
  padding: 2rem 1rem;
  text-align: center;
  color: #94a3b8;
  font-size: 0.9rem;
  font-style: italic;
}

.delete-btn {
  opacity: 0;
  background: #fee2e2;
  border: none;
  color: #ef4444;
  padding: 0.4rem;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.history-item:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  background: #fecaca;
  transform: scale(1.1);
}

@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    height: 100vh;
    left: 0;
    transform: translateX(-100%);
    transition: transform 0.3s ease;
  }
}
</style>
