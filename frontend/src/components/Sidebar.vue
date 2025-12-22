<template>
  <aside class="sidebar">
    <!-- Brand Logo -->
    <div class="brand-logo" @click="router.push('/home')">
      CSSite
    </div>

    <!-- Navigation Icons -->
    <nav class="nav-icons">
      <button 
        class="nav-btn" 
        :class="{ active: currentRoute === 'Home' }"
        @click="router.push('/home')"
        title="논문 검색"
      >
        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
          <circle cx="11" cy="11" r="8"></circle>
          <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
        </svg>
      </button>
      
      <button 
        class="nav-btn" 
        :class="{ active: currentRoute === 'History' }"
        @click="router.push('/history')" 
        title="대화 기록"
      >
        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
          <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
        </svg>
      </button>

      <button 
        class="nav-btn" 
        :class="{ active: currentRoute === 'MyPage' }"
        @click="router.push('/mypage')"
        title="마이페이지"
      >
        <svg viewBox="0 0 24 24" width="20" height="20" stroke="currentColor" stroke-width="2" fill="none">
          <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
          <circle cx="12" cy="7" r="4"></circle>
        </svg>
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

// Mock history data
const historyItems = ref([
  { id: 1, title: 'Attention Is All You Need' },
  { id: 2, title: 'BERT: Pre-training of Deep Bidirectional Transformers' },
  { id: 3, title: 'GPT-3: Language Models are Few-Shot Learners' },
])

const goToHistory = (item) => {
  console.log('Go to history:', item)
}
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
  font-size: 1.5rem;
  font-weight: 800;
  color: #2c3e50;
  margin-bottom: 2rem;
  cursor: pointer;
  letter-spacing: -0.5px;
}

.nav-icons {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 2rem;
  padding-bottom: 1.5rem;
  border-bottom: 1px solid #e9ecef;
}

.nav-btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  border: 1px solid transparent;
  background: transparent;
  color: #6c757d;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.nav-btn:hover {
  background-color: #e9ecef;
  color: #2c3e50;
}

.nav-btn.active {
  background-color: #e9ecef;
  color: #42b883;
  border-color: #e9ecef;
}

.section-title {
  font-size: 0.75rem;
  text-transform: uppercase;
  color: #adb5bd;
  font-weight: 600;
  margin-bottom: 1rem;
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
  gap: 0.75rem;
  padding: 0.75rem;
  border-radius: 8px;
  cursor: pointer;
  transition: background-color 0.2s;
  font-size: 0.9rem;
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
