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
    <div class="history-section">
      <h3 class="section-title">최근 기록</h3>
      <div class="history-list">
        <!-- Mock Data for now -->
        <div v-for="item in historyItems" :key="item.id" class="history-item" @click="goToHistory(item)">
          <span class="history-icon">📄</span>
          <span class="history-text">{{ item.title }}</span>
        </div>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()

const currentRoute = computed(() => route.name)

// Load recent history from localStorage
const historyItems = ref([])

const loadHistory = () => {
  const raw = localStorage.getItem('recent_history')
  if (!raw) return
  try {
    const arr = JSON.parse(raw)
    historyItems.value = Array.isArray(arr) ? arr : []
  } catch (e) {
    console.error('Failed to parse recent_history', e)
    historyItems.value = []
  }
}

loadHistory()

const goToHistory = (item) => {
  if (!item || !item.id) return
  router.push(`/history/${item.id}`)
}

// Listen for storage changes from other tabs/windows
window.addEventListener('storage', (e) => {
  if (e.key === 'recent_history') loadHistory()
})

// Custom event for same-tab updates
window.addEventListener('recent_history_updated', () => loadHistory())
</script>

<style scoped>
.sidebar {
  width: 260px;
  height: 100vh;
  background-color: #f8f9fa;
  border-right: 1px solid #e9ecef;
  display: flex;
  flex-direction: column;
  padding: 1.5rem;
  position: fixed;
  left: 0;
  top: 0;
  z-index: 100;
}

.brand-logo {
  font-size: 1.25rem;
  font-weight: 800;
  color: #2c3e50;
  margin-bottom: 1.5rem;
  cursor: pointer;
  padding-left: 0.5rem; /* 로고 위치 미세 조정 */
}

/* 변경된 네비게이션 스타일 */
.nav-menu {
  display: flex;
  flex-direction: column; /* 세로 배치 */
  gap: 0.5rem;
  margin-bottom: 2rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #e9ecef;
}

.nav-item {
  width: 100%;
  padding: 0.6rem 0.8rem;
  border-radius: 8px;
  border: none;
  background: transparent;
  color: #495057;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 0.6rem; /* 아이콘과 텍스트 사이 간격 */
  transition: all 0.2s;
  font-size: 0.9rem;
  font-weight: 500;
}

.nav-item svg {
  width: 18px;
  height: 18px;
}

.nav-item:hover {
  background-color: #e9ecef;
  color: #2c3e50;
}

.nav-item.active {
  background-color: #e6f4ea; /* 활성 상태 배경색 (연한 초록) */
  color: #1e7e34; /* 활성 상태 텍스트색 (진한 초록) */
  font-weight: 600;
}

.section-title {
  font-size: 0.75rem;
  text-transform: uppercase;
  color: #adb5bd;
  font-weight: 600;
  margin-bottom: 0.75rem;
  padding-left: 0.5rem;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  overflow-y: auto;
}

.history-item {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.5rem 0.75rem;
  border-radius: 8px;
  cursor: pointer;
  transition: background-color 0.2s;
  font-size: 0.85rem;
  color: #495057;
}

.history-item:hover {
  background-color: #e9ecef;
}

.history-text {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
