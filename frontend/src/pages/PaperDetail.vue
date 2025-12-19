<template>
  <div class="paper-detail-container">
    <!-- Loading State -->
    <div v-if="isLoading" class="loading-container">
      <div class="spinner-large"></div>
      <p>논문 정보를 불러오는 중...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error-container">
      <span class="error-icon">⚠️</span>
      <p>{{ error }}</p>
      <button @click="$router.push('/home')" class="back-button">목록으로 돌아가기</button>
    </div>

    <!-- Paper Content -->
    <div v-else-if="paper" class="paper-content">
      <!-- Header -->
      <div class="paper-header">
        <div class="breadcrumb">
          <router-link to="/home" class="breadcrumb-link">논문 목록</router-link>
          <span class="breadcrumb-separator">›</span>
          <span class="breadcrumb-current">논문 상세</span>
        </div>

        <div class="header-tags">
          <span class="category-badge">{{ paper.category?.code || paper.category }}</span>
          <span v-for="topic in paper.topics" :key="topic.id || topic" class="topic-tag">
            {{ topic.name || topic }}
          </span>
        </div>

        <h1 class="paper-title">{{ paper.title }}</h1>
        
        <p class="paper-authors">{{ paper.authors }}</p>
        
        <div class="paper-meta">
          <span class="meta-item">📅 {{ formatDate(paper.published_at) }}</span>
          <a :href="paper.url" target="_blank" class="arxiv-link">
            arXiv에서 보기 →
          </a>
        </div>
      </div>

      <!-- Abstract Section -->
      <div class="section">
        <h2 class="section-title">📝 Abstract</h2>
        <p class="abstract-text">{{ paper.summary }}</p>
      </div>

      <!-- Summary Tabs -->
      <div class="section">
        <h2 class="section-title">💡 난이도별 요약</h2>
        <p class="section-description">
          논문의 내용을 난이도별로 쉽게 요약한 내용을 확인하세요
        </p>

        <div class="summary-tabs">
          <button
            v-for="level in summaryLevels"
            :key="level.value"
            :class="['tab-button', { active: activeSummaryLevel === level.value }]"
            @click="selectSummaryLevel(level.value)"
          >
            {{ level.icon }} {{ level.label }}
          </button>
        </div>

        <!-- Summary Content -->
        <div class="summary-content">
          <div v-if="isSummaryLoading" class="summary-loading">
            <div class="spinner"></div>
            <p>요약을 생성하는 중...</p>
          </div>
          
          <div v-else-if="summaryError" class="summary-error">
            {{ summaryError }}
          </div>
          
          <div v-else-if="currentSummary" class="summary-text">
            {{ currentSummary }}
          </div>
          
          <div v-else class="summary-empty">
            위 탭을 클릭하여 요약을 확인하세요
          </div>
        </div>
      </div>

      <!-- Reviews Section (준비중) -->
      <div class="section">
        <h2 class="section-title">⭐ 리뷰</h2>
        <div class="coming-soon">
          <span class="coming-soon-icon">🚧</span>
          <p>리뷰 기능은 곧 추가될 예정입니다</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { getPaperDetail, getPaperSummary } from '@/services/paperService'

const route = useRoute()
const router = useRouter()

const paper = ref(null)
const isLoading = ref(false)
const error = ref('')

const activeSummaryLevel = ref('')
const currentSummary = ref('')
const isSummaryLoading = ref(false)
const summaryError = ref('')

const summaryLevels = [
  { value: 'basic', label: '초급', icon: '🌱' },
  { value: 'intermediate', label: '중급', icon: '🌿' },
  { value: 'advanced', label: '고급', icon: '🌳' }
]

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', { 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric' 
  })
}

const fetchPaperDetail = async () => {
  isLoading.value = true
  error.value = ''
  
  try {
    const paperId = route.params.id
    paper.value = await getPaperDetail(paperId)
  } catch (err) {
    error.value = '논문 정보를 불러오는데 실패했습니다'
    console.error('Failed to fetch paper detail:', err)
  } finally {
    isLoading.value = false
  }
}

const selectSummaryLevel = async (level) => {
  if (activeSummaryLevel.value === level) return
  
  activeSummaryLevel.value = level
  isSummaryLoading.value = true
  summaryError.value = ''
  currentSummary.value = ''
  
  try {
    const result = await getPaperSummary(paper.value.id, level)
    currentSummary.value = result.content
  } catch (err) {
    summaryError.value = '요약을 불러오는데 실패했습니다'
    console.error('Failed to fetch summary:', err)
  } finally {
    isSummaryLoading.value = false
  }
}

onMounted(() => {
  fetchPaperDetail()
})
</script>

<style scoped>
.paper-detail-container {
  max-width: 900px;
  margin: 0 auto;
  padding: 2rem;
}

/* Loading & Error States */
.loading-container,
.error-container {
  text-align: center;
  padding: 4rem 2rem;
}

.spinner-large {
  width: 60px;
  height: 60px;
  border: 5px solid rgba(102, 126, 234, 0.2);
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-icon {
  font-size: 4rem;
  display: block;
  margin-bottom: 1rem;
}

.back-button {
  margin-top: 1rem;
  padding: 0.8rem 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 25px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.back-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
}

/* Paper Header */
.paper-header {
  background: white;
  padding: 2rem;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-bottom: 2rem;
}

.breadcrumb {
  margin-bottom: 1rem;
  font-size: 0.9rem;
}

.breadcrumb-link {
  color: #667eea;
  text-decoration: none;
  font-weight: 600;
}

.breadcrumb-link:hover {
  text-decoration: underline;
}

.breadcrumb-separator {
  margin: 0 0.5rem;
  color: #ccc;
}

.breadcrumb-current {
  color: #7f8c8d;
}

.header-tags {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
  margin-bottom: 1.5rem;
}

.category-badge {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0.4rem 1rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 600;
}

.topic-tag {
  background: #f0f0f0;
  color: #666;
  padding: 0.4rem 0.8rem;
  border-radius: 15px;
  font-size: 0.8rem;
  font-weight: 500;
}

.paper-title {
  font-size: 2rem;
  font-weight: 700;
  color: #2c3e50;
  line-height: 1.4;
  margin: 1rem 0;
}

.paper-authors {
  color: #7f8c8d;
  font-size: 1.1rem;
  font-style: italic;
  margin: 1rem 0;
}

.paper-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 1.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid #f0f0f0;
}

.meta-item {
  color: #95a5a6;
  font-size: 0.95rem;
}

.arxiv-link {
  color: #667eea;
  text-decoration: none;
  font-weight: 600;
  transition: all 0.3s;
}

.arxiv-link:hover {
  text-decoration: underline;
}

/* Sections */
.section {
  background: white;
  padding: 2rem;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-bottom: 2rem;
}

.section-title {
  font-size: 1.5rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 1rem;
}

.section-description {
  color: #7f8c8d;
  margin-bottom: 1.5rem;
  line-height: 1.6;
}

.abstract-text {
  color: #555;
  line-height: 1.8;
  font-size: 1.05rem;
}

/* Summary Tabs */
.summary-tabs {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.tab-button {
  flex: 1;
  padding: 1rem;
  border: 2px solid #e0e0e0;
  background: white;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.tab-button:hover {
  border-color: #667eea;
}

.tab-button.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

.summary-content {
  background: #f8f9fa;
  padding: 2rem;
  border-radius: 12px;
  min-height: 200px;
}

.summary-loading {
  text-align: center;
  color: #667eea;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid rgba(102, 126, 234, 0.2);
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

.summary-error {
  color: #e74c3c;
  text-align: center;
  padding: 2rem;
}

.summary-text {
  color: #2c3e50;
  line-height: 1.8;
  font-size: 1.05rem;
  white-space: pre-wrap;
}

.summary-empty {
  text-align: center;
  color: #95a5a6;
  padding: 2rem;
}

/* Coming Soon */
.coming-soon {
  text-align: center;
  padding: 3rem;
  color: #95a5a6;
}

.coming-soon-icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 1rem;
}

/* Responsive */
@media (max-width: 768px) {
  .paper-detail-container {
    padding: 1rem;
  }

  .paper-title {
    font-size: 1.5rem;
  }

  .summary-tabs {
    flex-direction: column;
  }

  .paper-meta {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
}
</style>
