<template>
  <div class="video-recommendation-page">
    <div class="container">
      <h1>🎥 YouTube 영상 기반 논문 추천</h1>
      <p class="subtitle">YouTube 영상 링크를 입력하면 관련 논문을 추천해드립니다</p>

      <!-- Step 1: YouTube URL 입력 -->
      <div v-if="step === 1" class="step-card">
        <h2>1️⃣ YouTube 링크 입력</h2>
        <div class="input-group">
          <input
            v-model="youtubeUrl"
            type="text"
            placeholder="https://www.youtube.com/watch?v=..."
            class="url-input"
            @keyup.enter="handleSubmitUrl"
          />
          <button @click="handleSubmitUrl" :disabled="loading || !youtubeUrl" class="btn-primary">
            {{ loading ? '처리 중...' : '분석 시작' }}
          </button>
        </div>
        
        <div v-if="error" class="error-message">
          {{ error }}
        </div>
      </div>

      <!-- Step 2: 요약 난이도 선택 -->
      <div v-if="step === 2" class="step-card">
        <h2>2️⃣ 요약 난이도 선택</h2>
        <div class="video-info" v-if="videoData">
          <p><strong>비디오:</strong> {{ videoData.title || videoData.youtube_id }}</p>
          <p v-if="videoData.channel"><strong>채널:</strong> {{ videoData.channel }}</p>
        </div>
        
        <div class="level-buttons">
          <button
            v-for="level in levels"
            :key="level.value"
            @click="selectLevel(level.value)"
            :disabled="loading"
            class="level-btn"
            :class="{ active: selectedLevel === level.value }"
          >
            <div class="level-icon">{{ level.icon }}</div>
            <div class="level-name">{{ level.name }}</div>
            <div class="level-desc">{{ level.description }}</div>
          </button>
        </div>

        <button @click="handleGenerateSummary" :disabled="loading || !selectedLevel" class="btn-primary mt-4">
          {{ loading ? '요약 생성 중...' : '요약 생성 및 논문 추천' }}
        </button>
      </div>

      <!-- Step 3: 요약 및 추천 논문 표시 -->
      <div v-if="step === 3" class="step-card">
        <h2>3️⃣ 요약 및 추천 논문</h2>

        <!-- 요약 -->
        <div v-if="summaryData" class="summary-section">
          <h3>📝 영상 요약 ({{ selectedLevel }})</h3>
          <div class="summary-content">
            {{ summaryData.content }}
          </div>
        </div>

        <!-- 추천 논문 -->
        <div v-if="recommendedPapers" class="papers-section">
          <h3>📚 추천 논문 ({{ recommendedPapers.length }}개)</h3>
          
          <div v-if="recommendedPapers.length === 0" class="no-papers">
            추천할 논문이 없습니다.
          </div>

          <div v-else class="papers-grid">
            <PaperCard
              v-for="paper in recommendedPapers"
              :key="paper.id"
              :paper="paper"
            />
          </div>
        </div>

        <!-- 다시 시작 버튼 -->
        <button @click="reset" class="btn-secondary mt-4">
          새로운 영상 분석하기
        </button>
      </div>

      <!-- 로딩 오버레이 -->
      <div v-if="loading" class="loading-overlay">
        <div class="spinner"></div>
        <p>{{ loadingMessage }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { createVideoFromUrl, getVideoSummary, getRecommendedPapers } from '@/services/videoService'
import PaperCard from '@/components/PaperCard.vue'

// 상태 관리
const step = ref(1)
const youtubeUrl = ref('')
const videoData = ref(null)
const selectedLevel = ref('basic')
const summaryData = ref(null)
const recommendedPapers = ref(null)
const loading = ref(false)
const loadingMessage = ref('')
const error = ref('')

// 난이도 옵션
const levels = [
  {
    value: 'basic',
    name: '초급',
    icon: '🌱',
    description: '쉽고 간단한 요약'
  },
  {
    value: 'intermediate',
    name: '중급',
    icon: '🌿',
    description: '적절한 수준의 요약'
  },
  {
    value: 'advanced',
    name: '고급',
    icon: '🌳',
    description: '심화된 전문적 요약'
  }
]

// YouTube URL 제출
const handleSubmitUrl = async () => {
  if (!youtubeUrl.value) return

  loading.value = true
  loadingMessage.value = 'YouTube 영상을 분석하고 자막을 추출하는 중...'
  error.value = ''

  try {
    const response = await createVideoFromUrl(youtubeUrl.value)
    videoData.value = response.video || response
    step.value = 2
  } catch (err) {
    error.value = err.response?.data?.detail || '영상 처리 중 오류가 발생했습니다'
    console.error('Video creation error:', err)
  } finally {
    loading.value = false
    loadingMessage.value = ''
  }
}

// 난이도 선택
const selectLevel = (level) => {
  selectedLevel.value = level
}

// 요약 생성 및 논문 추천
const handleGenerateSummary = async () => {
  if (!videoData.value || !selectedLevel.value) return

  loading.value = true
  error.value = ''

  try {
    // 1. 요약 생성
    loadingMessage.value = '영상 요약을 생성하는 중...'
    summaryData.value = await getVideoSummary(videoData.value.id, selectedLevel.value)

    // 2. 논문 추천
    loadingMessage.value = '관련 논문을 찾는 중...'
    recommendedPapers.value = await getRecommendedPapers(videoData.value.id, selectedLevel.value)

    step.value = 3
  } catch (err) {
    error.value = err.response?.data?.detail || '요약 생성 또는 논문 추천 중 오류가 발생했습니다'
    console.error('Summary/Recommendation error:', err)
  } finally {
    loading.value = false
    loadingMessage.value = ''
  }
}

// 초기화
const reset = () => {
  step.value = 1
  youtubeUrl.value = ''
  videoData.value = null
  selectedLevel.value = 'basic'
  summaryData.value = null
  recommendedPapers.value = null
  error.value = ''
}
</script>

<style scoped>
.video-recommendation-page {
  min-height: 100vh;
  padding: 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
}

h1 {
  color: white;
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
  text-align: center;
}

.subtitle {
  color: rgba(255, 255, 255, 0.9);
  text-align: center;
  margin-bottom: 2rem;
}

.step-card {
  background: white;
  border-radius: 16px;
  padding: 2rem;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
}

.step-card h2 {
  color: #333;
  margin-bottom: 1.5rem;
}

.input-group {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.url-input {
  flex: 1;
  padding: 1rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.url-input:focus {
  outline: none;
  border-color: #667eea;
}

.btn-primary {
  padding: 1rem 2rem;
  background: #667eea;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  white-space: nowrap;
}

.btn-primary:hover:not(:disabled) {
  background: #5568d3;
  transform: translateY(-2px);
}

.btn-primary:disabled {
  background: #ccc;
  cursor: not-allowed;
}

.btn-secondary {
  padding: 1rem 2rem;
  background: white;
  color: #667eea;
  border: 2px solid #667eea;
  border-radius: 8px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-secondary:hover {
  background: #667eea;
  color: white;
}

.error-message {
  padding: 1rem;
  background: #fee;
  color: #c33;
  border-radius: 8px;
  margin-top: 1rem;
}

.video-info {
  background: #f5f5f5;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1.5rem;
}

.level-buttons {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 1rem;
}

.level-btn {
  padding: 1.5rem;
  background: white;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  text-align: center;
}

.level-btn:hover {
  border-color: #667eea;
  transform: translateY(-4px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}

.level-btn.active {
  border-color: #667eea;
  background: #f0f4ff;
}

.level-icon {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.level-name {
  font-weight: 600;
  color: #333;
  margin-bottom: 0.25rem;
}

.level-desc {
  font-size: 0.875rem;
  color: #666;
}

.summary-section {
  margin-bottom: 2rem;
}

.summary-section h3 {
  color: #333;
  margin-bottom: 1rem;
}

.summary-content {
  background: #f9f9f9;
  padding: 1.5rem;
  border-radius: 8px;
  line-height: 1.8;
  white-space: pre-wrap;
}

.papers-section h3 {
  color: #333;
  margin-bottom: 1rem;
}

.papers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
}

.no-papers {
  text-align: center;
  padding: 2rem;
  color: #666;
}

.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-overlay p {
  color: white;
  margin-top: 1rem;
  font-size: 1.1rem;
}

.mt-4 {
  margin-top: 2rem;
}
</style>