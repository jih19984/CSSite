<template>
  <div class="paper-detail-container" v-if="paper">
    <button @click="$router.back()" class="back-btn">← 돌아가기</button>
    
    <div class="paper-header">
      <div class="tags">
        <span class="category">{{ paper.category.name }}</span>
      </div>
      <h1 class="title">{{ paper.title }}</h1>
      <p class="authors">{{ paper.authors }}</p>
      <div class="meta">
        <span>{{ formatDate(paper.published_at) }}</span>
        <a :href="paper.url" target="_blank" class="arxiv-link">arXiv 원문 보기</a>
      </div>
    </div>

    <!-- 1. 원본 Abstract 섹션 -->
    <div class="section">
      <h2>Abstract</h2>
      <p class="abstract">{{ paper.summary }}</p>
    </div>

    <!-- 2. 난이도별 요약 섹션 -->
    <div class="section">
      <div class="summary-header">
        <h2>AI Summary</h2>
        <div class="level-tabs">
          <button 
            v-for="level in levels" 
            :key="level.value"
            :class="['level-btn', { active: currentLevel === level.value }]"
            @click="changeLevel(level.value)"
            :disabled="generatingLevel === level.value"
          >
            {{ level.label }}
          </button>
        </div>
      </div>
      
      <div class="summary-content">
        <!-- 요약이 있는 경우 -->
        <p v-if="currentSummary && !generatingLevel" class="summary-text">{{ currentSummary }}</p>
        
        <!-- 요약 생성 중 -->
        <div v-else-if="generatingLevel === currentLevel" class="generating">
          <div class="spinner"></div>
          <p>AI가 요약을 생성하고 있습니다...</p>
        </div>
        
        <!-- 요약이 없는 경우 - 생성 버튼 표시 -->
        <div v-else class="no-summary">
          <p class="warning-text">⚠️ 해당 난이도의 요약본이 아직 없습니다.</p>
          <button @click="generateSummary" class="generate-btn">
            📝 {{ currentLevel }} 요약 생성하기
          </button>
        </div>

        <!-- 에러 메시지 -->
        <div v-if="summaryError" class="error-message">
          {{ summaryError }}
        </div>
      </div>
    </div>

    <!-- Recommendations Section -->
    <div class="section recommendations">
      <h2>추천 논문</h2>
      <div v-if="recommendations.length > 0" class="rec-grid">
        <div v-for="rec in recommendations" :key="rec.id" class="rec-card" @click="$router.push(`/paper/${rec.id}`)">
          <h4>{{ rec.title }}</h4>
          <p>{{ rec.authors }}</p>
        </div>
      </div>
      <p v-else>추천 논문을 불러오는 중...</p>
    </div>
  </div>
  <div v-else class="loading">
    <div class="spinner"></div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, computed } from 'vue'
import { useRoute } from 'vue-router'
import * as paperService from '@/services/paperService'

const route = useRoute()
const paper = ref(null)
const recommendations = ref([])
const currentLevel = ref('basic')
const generatingLevel = ref(null)
const summaryError = ref('')

const levels = [
  { value: 'basic', label: 'Basic' },
  { value: 'intermediate', label: 'Intermediate' },
  { value: 'advanced', label: 'Advanced' }
]

const currentSummary = computed(() => {
  if (!paper.value || !paper.value.summaries) return null
  const summaryObj = paper.value.summaries.find(s => s.level === currentLevel.value)
  return summaryObj ? summaryObj.content : null
})

const formatDate = (date) => new Date(date).toLocaleDateString()

const loadPaper = async (id) => {
  try {
    paper.value = null
    recommendations.value = []
    paper.value = await paperService.getPaperDetail(id)
    // Fetch recommendations
    // recommendations.value = await paperService.getRecommendations(id)
  } catch (e) {
    console.error(e)
  }
}

const changeLevel = (level) => {
  currentLevel.value = level
  summaryError.value = ''
}

const generateSummary = async () => {
  if (!paper.value) return
  
  generatingLevel.value = currentLevel.value
  summaryError.value = ''

  try {
    const summaryData = await paperService.generateSummary(paper.value.id, currentLevel.value)
    
    // 생성된 요약을 paper.summaries에 추가
    if (!paper.value.summaries) {
      paper.value.summaries = []
    }
    
    // 기존 요약이 있으면 업데이트, 없으면 추가
    const existingIndex = paper.value.summaries.findIndex(s => s.level === currentLevel.value)
    if (existingIndex !== -1) {
      paper.value.summaries[existingIndex] = summaryData
    } else {
      paper.value.summaries.push(summaryData)
    }
  } catch (err) {
    console.error('Failed to generate summary:', err)
    summaryError.value = err.response?.data?.error || '요약 생성에 실패했습니다. 잠시 후 다시 시도해주세요.'
  } finally {
    generatingLevel.value = null
  }
}

onMounted(() => {
  loadPaper(route.params.id)
})

watch(() => route.params.id, (newId) => {
  if (newId) loadPaper(newId)
})
</script>

<style scoped>
.paper-detail-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 2rem;
}

.back-btn {
  background: none;
  border: none;
  color: #6c757d;
  cursor: pointer;
  font-size: 1rem;
  margin-bottom: 2rem;
  padding: 0;
  transition: color 0.2s;
}

.back-btn:hover {
  color: #495057;
}

.paper-header {
  margin-bottom: 3rem;
}

.category {
  background: #e6f4ea;
  color: #1e7e34;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
}

.title {
  font-size: 2rem;
  margin: 1rem 0;
  color: #2c3e50;
  line-height: 1.3;
}

.authors {
  color: #6c757d;
  font-size: 1.1rem;
  margin-bottom: 1rem;
}

.meta {
  display: flex;
  gap: 1rem;
  align-items: center;
  color: #adb5bd;
}

.arxiv-link {
  color: #42b983;
  font-weight: 600;
  text-decoration: none;
  transition: color 0.2s;
}

.arxiv-link:hover {
  color: #3aa876;
}

.section {
  margin-bottom: 3rem;
}

.section h2 {
  font-size: 1.5rem;
  margin-bottom: 1rem;
  color: #2c3e50;
}

.abstract {
  line-height: 1.8;
  color: #495057;
  font-size: 1.05rem;
}

.summary-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  flex-wrap: wrap;
  gap: 1rem;
}

.level-tabs {
  display: flex;
  gap: 0.5rem;
  background: #f1f3f5;
  padding: 0.25rem;
  border-radius: 8px;
}

.level-btn {
  border: none;
  background: none;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: 500;
  color: #495057;
  cursor: pointer;
  transition: all 0.2s;
}

.level-btn:hover:not(:disabled) {
  color: #212529;
}

.level-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.level-btn.active {
  background: white;
  color: #42b983;
  font-weight: 600;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.summary-content {
  background: #f8f9fa;
  padding: 2rem;
  border-radius: 12px;
  min-height: 150px;
}

.summary-text {
  line-height: 1.8;
  color: #495057;
  font-size: 1.05rem;
  margin: 0;
}

.no-summary {
  text-align: center;
  padding: 2rem;
}

.warning-text {
  color: #868e96;
  margin-bottom: 1.5rem;
  font-size: 1rem;
}

.generate-btn {
  padding: 0.875rem 1.75rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.generate-btn:hover {
  background-color: #3aa876;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(66, 185, 131, 0.3);
}

.generating {
  text-align: center;
  padding: 2rem;
}

.generating .spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e9ecef;
  border-top-color: #42b983;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

.generating p {
  color: #868e96;
  font-size: 1rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-message {
  margin-top: 1rem;
  padding: 1rem;
  background: #fee;
  color: #c33;
  border-radius: 8px;
  border-left: 4px solid #c33;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.loading .spinner {
  width: 50px;
  height: 50px;
  border: 4px solid #e9ecef;
  border-top-color: #42b983;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}
</style>
