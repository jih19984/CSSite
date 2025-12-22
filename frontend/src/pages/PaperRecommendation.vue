<template>
  <div class="recommendation-container">
    <header class="page-header">
      <h1 class="page-title">논문 추천</h1>
      <p class="page-subtitle">관심 있는 주제의 유튜브 영상이나 PDF를 업로드하여 관련 논문을 추천받으세요.</p>
    </header>

    <!-- 입력 섹션 (처음 화면) -->
    <div v-if="!showResults" class="input-section">
      <!-- YouTube Link Input -->
      <div class="input-card">
        <h3>🎥 YouTube 링크</h3>
        <div class="input-group">
          <input 
            v-model="youtubeLink" 
            type="text" 
            placeholder="https://www.youtube.com/watch?v=..."
            class="url-input"
            @keyup.enter="submitYoutube"
          />
          <button @click="submitYoutube" class="action-button" :disabled="!youtubeLink || loading">
            {{ loading ? '분석 중...' : '분석 및 추천' }}
          </button>
        </div>
      </div>

      <div class="divider">또는</div>

      <!-- PDF Upload -->
      <div class="input-card">
        <h3>📄 PDF 업로드</h3>
        <div class="upload-area" @dragover.prevent @drop.prevent="handleFileDrop">
          <input 
            type="file" 
            ref="fileInput" 
            accept=".pdf" 
            class="file-input" 
            @change="handleFileSelect"
            style="display: none"
          />
          <div class="upload-placeholder" @click="$refs.fileInput.click()">
            <span v-if="!selectedFile">PDF 파일을 드래그하거나 클릭하여 업로드하세요</span>
            <span v-else class="file-name">📎 {{ selectedFile.name }}</span>
          </div>
          <button v-if="selectedFile" @click="submitPdf" class="action-button mt-2">
            분석 및 추천
          </button>
        </div>
      </div>
    </div>

    <!-- 에러 메시지 -->
    <div v-if="error" class="error-message">
      {{ error }}
      <button @click="resetError" class="close-btn">✕</button>
    </div>

    <!-- 결과 섹션 -->
    <div v-if="showResults" class="results-section">
      <!-- 요약 -->
      <div v-if="summaryData" class="summary-card">
        <div class="card-header">
          <h3>📝 영상 요약</h3>
        </div>
        <div class="summary-content">
          {{ summaryData.content }}
        </div>
      </div>

      <!-- 추천 논문 -->
      <div class="papers-section">
        <div class="section-header">
          <h3>📚 추천 논문</h3>
          <span class="paper-count">{{ recommendedPapers?.length || 0 }}개</span>
        </div>

        <div v-if="!recommendedPapers || recommendedPapers.length === 0" class="no-results">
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
      <button @click="reset" class="reset-button">
        ← 새로운 영상 분석하기
      </button>
    </div>

    <!-- 로딩 오버레이 -->
    <div v-if="loading" class="loading-overlay">
      <div class="spinner"></div>
      <p class="loading-text">{{ loadingMessage }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { createVideoFromUrl, getVideoSummary, getRecommendedPapers } from '@/services/videoService'
import PaperCard from '@/components/PaperCard.vue'

// 상태 관리
const youtubeLink = ref('')
const selectedFile = ref(null)
const fileInput = ref(null)
const selectedLevel = ref('basic') // 기본값으로 고정
const loading = ref(false)
const loadingMessage = ref('')
const error = ref('')
const showResults = ref(false)

// 결과 데이터
const videoData = ref(null)
const summaryData = ref(null)
const recommendedPapers = ref(null)

// YouTube 분석
const submitYoutube = async () => {
  if (!youtubeLink.value) return

  loading.value = true
  error.value = ''
  showResults.value = false

  try {
    // 1. 비디오 등록 및 자막 추출
    loadingMessage.value = 'YouTube 영상 자막을 추출하는 중...'
    const response = await createVideoFromUrl(youtubeLink.value)
    videoData.value = response.video || response

    // 2. 요약 생성
    loadingMessage.value = '영상 요약을 생성하는 중...'
    summaryData.value = await getVideoSummary(videoData.value.id, selectedLevel.value)

    // 3. 논문 추천
    loadingMessage.value = '관련 논문을 찾는 중...'
    recommendedPapers.value = await getRecommendedPapers(videoData.value.id, selectedLevel.value)

    showResults.value = true
  } catch (err) {
    console.error('YouTube analysis error:', err)
    error.value = err.response?.data?.detail || '영상 분석 중 오류가 발생했습니다.'
  } finally {
    loading.value = false
    loadingMessage.value = ''
  }
}

// PDF 업로드
const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
  } else {
    alert('PDF 파일만 업로드 가능합니다.')
  }
}

const handleFileDrop = (event) => {
  const file = event.dataTransfer.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
  } else {
    alert('PDF 파일만 업로드 가능합니다.')
  }
}

const submitPdf = () => {
  console.log('Submitting PDF:', selectedFile.value)
  // TODO: PDF 업로드 API 구현 시 추가
  alert('PDF 업로드 기능은 곧 제공될 예정입니다.')
}

// 초기화
const reset = () => {
  youtubeLink.value = ''
  selectedFile.value = ''
  selectedLevel.value = 'basic'
  videoData.value = null
  summaryData.value = null
  recommendedPapers.value = null
  showResults.value = false
  error.value = ''
}

const resetError = () => {
  error.value = ''
}
</script>

<style scoped>
.recommendation-container {
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  min-height: 100vh;
}

.page-header {
  margin-bottom: 3rem;
  text-align: center;
}

.page-title {
  font-size: 2rem;
  font-weight: 700;
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.page-subtitle {
  color: #6c757d;
}

.input-section {
  display: flex;
  flex-direction: column;
  gap: 2rem;
  max-width: 800px;
  margin: 0 auto;
}

.input-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: box-shadow 0.3s;
}

.input-card:hover {
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
}

.input-card h3 {
  margin-bottom: 1rem;
  color: #2c3e50;
  font-size: 1.2rem;
  font-weight: 600;
}

.input-group {
  display: flex;
  gap: 1rem;
}

.url-input {
  flex: 1;
  padding: 0.875rem;
  border: 2px solid #e9ecef;
  border-radius: 8px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.url-input:focus {
  outline: none;
  border-color: #42b983;
}

.action-button {
  padding: 0.875rem 1.75rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  white-space: nowrap;
}

.action-button:disabled {
  background-color: #a8d5c2;
  cursor: not-allowed;
}

.action-button:hover:not(:disabled) {
  background-color: #3aa876;
  transform: translateY(-2px);
}

.divider {
  text-align: center;
  color: #adb5bd;
  font-weight: 500;
  position: relative;
  margin: 1rem 0;
}

.divider::before,
.divider::after {
  content: "";
  position: absolute;
  top: 50%;
  width: 45%;
  height: 1px;
  background-color: #e9ecef;
}

.divider::before { left: 0; }
.divider::after { right: 0; }

.upload-area {
  border: 2px dashed #dee2e6;
  border-radius: 8px;
  padding: 2rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.upload-area:hover {
  border-color: #42b983;
  background: #f8fff8;
}

.upload-placeholder {
  color: #6c757d;
}

.file-name {
  color: #2c3e50;
  font-weight: 600;
}

.error-message {
  position: relative;
  background: #fee;
  color: #c33;
  padding: 1rem 3rem 1rem 1rem;
  border-radius: 8px;
  margin: 1rem auto;
  max-width: 800px;
  border-left: 4px solid #c33;
}

.close-btn {
  position: absolute;
  top: 50%;
  right: 1rem;
  transform: translateY(-50%);
  background: none;
  border: none;
  color: #c33;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  line-height: 1;
}

.results-section {
  animation: fadeIn 0.5s ease-in;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

.summary-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  margin-bottom: 2rem;
}

.card-header {
  margin-bottom: 1.5rem;
}

.card-header h3 {
  font-size: 1.3rem;
  color: #2c3e50;
  margin: 0;
}

.summary-content {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  line-height: 1.8;
  white-space: pre-wrap;
  color: #495057;
}

.papers-section {
  margin-bottom: 2rem;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.section-header h3 {
  font-size: 1.3rem;
  color: #2c3e50;
  margin: 0;
}

.paper-count {
  background: #e9ecef;
  color: #495057;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.875rem;
  font-weight: 600;
}

.papers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 1.5rem;
}

.no-results {
  text-align: center;
  padding: 3rem;
  color: #6c757d;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.reset-button {
  display: block;
  margin: 2rem auto;
  padding: 1rem 2rem;
  background: white;
  color: #42b983;
  border: 2px solid #42b983;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.reset-button:hover {
  background: #42b983;
  color: white;
  transform: translateY(-2px);
}

.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.75);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(255, 255, 255, 0.3);
  border-top-color: #42b983;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.loading-text {
  color: white;
  margin-top: 1rem;
  font-size: 1.1rem;
  font-weight: 500;
}

.mt-2 {
  margin-top: 1rem;
}
</style>
