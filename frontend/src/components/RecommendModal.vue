<template>
  <div v-if="isOpen" class="modal-overlay" @click="closeModal">
    <div class="modal-content" @click.stop>
      <div class="modal-header">
        <h2>🎯 논문 추천받기</h2>
        <button class="close-button" @click="closeModal">✕</button>
      </div>

      <div class="modal-body">
        <p class="modal-description">
          YouTube URL 또는 PDF 파일을 업로드하여 관련 논문을 추천받으세요
        </p>

        <!-- Tab Selection -->
        <div class="tab-buttons">
          <button 
            :class="['tab-button', { active: activeTab === 'youtube' }]"
            @click="activeTab = 'youtube'"
          >
            📺 YouTube URL
          </button>
          <button 
            :class="['tab-button', { active: activeTab === 'pdf' }]"
            @click="activeTab = 'pdf'"
          >
            📄 PDF 업로드
          </button>
        </div>

        <!-- YouTube URL Input -->
        <div v-show="activeTab === 'youtube'" class="input-section">
          <label class="input-label">YouTube URL</label>
          <input 
            v-model="youtubeUrl"
            type="url"
            class="text-input"
            placeholder="https://www.youtube.com/watch?v=..."
          />
          <p class="input-hint">강의나 설명 영상의 URL을 입력하세요</p>
        </div>

        <!-- PDF Upload -->
        <div v-show="activeTab === 'pdf'" class="input-section">
          <label class="input-label">PDF 파일</label>
          <div 
            class="file-drop-zone"
            :class="{ 'drag-over': isDragging }"
            @drop="handleDrop"
            @dragover.prevent="isDragging = true"
            @dragleave="isDragging = false"
          >
            <input 
              ref="fileInput"
              type="file"
              accept=".pdf"
              @change="handleFileSelect"
              class="file-input"
            />
            <div v-if="!selectedFile" class="drop-zone-content">
              <span class="upload-icon">📁</span>
              <p>파일을 드래그하거나 클릭하여 선택하세요</p>
              <p class="file-hint">PDF 형식만 지원됩니다</p>
            </div>
            <div v-else class="selected-file">
              <span class="file-icon">📄</span>
              <span class="file-name">{{ selectedFile.name }}</span>
              <button @click.stop="clearFile" class="remove-file">✕</button>
            </div>
          </div>
        </div>

        <!-- Error Message -->
        <div v-if="error" class="error-message">
          {{ error }}
        </div>

        <!-- Loading State -->
        <div v-if="isLoading" class="loading-section">
          <div class="spinner"></div>
          <p>논문을 분석하고 추천하는 중...</p>
        </div>

        <!-- Recommendation Results -->
        <div v-if="recommendations.length > 0" class="results-section">
          <h3 class="results-title">추천 논문</h3>
          <div class="result-list">
            <div 
              v-for="paper in recommendations" 
              :key="paper.id"
              class="result-item"
              @click="goToPaper(paper.id)"
            >
              <div class="result-header">
                <h4 class="result-title">{{ paper.title }}</h4>
                <span class="similarity-score">{{ formatScore(paper.score) }}%</span>
              </div>
              <p class="result-authors">{{ paper.authors }}</p>
            </div>
          </div>
        </div>
      </div>

      <div class="modal-footer">
        <button 
          class="cancel-button" 
          @click="closeModal"
          :disabled="isLoading"
        >
          취소
        </button>
        <button 
          class="submit-button" 
          @click="submitRecommendation"
          :disabled="!canSubmit || isLoading"
        >
          {{ isLoading ? '분석 중...' : '추천 받기' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { recommendPapers } from '@/services/paperService'

const props = defineProps({
  isOpen: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close'])

const router = useRouter()
const activeTab = ref('youtube')
const youtubeUrl = ref('')
const selectedFile = ref(null)
const fileInput = ref(null)
const isDragging = ref(false)
const isLoading = ref(false)
const error = ref('')
const recommendations = ref([])

const canSubmit = computed(() => {
  if (activeTab.value === 'youtube') {
    return youtubeUrl.value.trim() !== ''
  }
  return selectedFile.value !== null
})

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
    error.value = ''
  } else {
    error.value = 'PDF 파일만 업로드 가능합니다'
  }
}

const handleDrop = (event) => {
  event.preventDefault()
  isDragging.value = false
  
  const file = event.dataTransfer.files[0]
  if (file && file.type === 'application/pdf') {
    selectedFile.value = file
    error.value = ''
  } else {
    error.value = 'PDF 파일만 업로드 가능합니다'
  }
}

const clearFile = () => {
  selectedFile.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const closeModal = () => {
  if (!isLoading.value) {
    resetForm()
    emit('close')
  }
}

const resetForm = () => {
  youtubeUrl.value = ''
  selectedFile.value = null
  error.value = ''
  recommendations.value = []
  activeTab.value = 'youtube'
}

const submitRecommendation = async () => {
  error.value = ''
  isLoading.value = true

  try {
    let payload = {}

    if (activeTab.value === 'youtube') {
      payload.youtube_url = youtubeUrl.value
    } else {
      // PDF를 Base64로 인코딩
      const base64 = await fileToBase64(selectedFile.value)
      payload.pdf_file = base64
    }

    const result = await recommendPapers(payload)
    recommendations.value = result.results || []
    
  } catch (err) {
    error.value = err.response?.data?.error || '추천을 받는 중 오류가 발생했습니다'
    console.error('Recommendation error:', err)
  } finally {
    isLoading.value = false
  }
}

const fileToBase64 = (file) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.readAsDataURL(file)
    reader.onload = () => resolve(reader.result.split(',')[1])
    reader.onerror = error => reject(error)
  })
}

const formatScore = (score) => {
  return Math.round(score * 100)
}

const goToPaper = (id) => {
  closeModal()
  router.push(`/paper/${id}`)
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2000;
  backdrop-filter: blur(4px);
}

.modal-content {
  background: white;
  border-radius: 20px;
  width: 90%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem 2rem;
  border-bottom: 1px solid #f0f0f0;
}

.modal-header h2 {
  margin: 0;
  font-size: 1.5rem;
  color: #2c3e50;
}

.close-button {
  background: none;
  border: none;
  font-size: 1.5rem;
  color: #95a5a6;
  cursor: pointer;
  transition: color 0.3s;
}

.close-button:hover {
  color: #e74c3c;
}

.modal-body {
  padding: 2rem;
}

.modal-description {
  color: #7f8c8d;
  margin-bottom: 1.5rem;
  line-height: 1.6;
}

.tab-buttons {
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

.input-section {
  margin-bottom: 1.5rem;
}

.input-label {
  display: block;
  font-weight: 600;
  color: #2c3e50;
  margin-bottom: 0.5rem;
}

.text-input {
  width: 100%;
  padding: 0.8rem;
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  font-size: 1rem;
  transition: border-color 0.3s;
}

.text-input:focus {
  outline: none;
  border-color: #667eea;
}

.input-hint {
  color: #95a5a6;
  font-size: 0.85rem;
  margin-top: 0.5rem;
}

.file-drop-zone {
  border: 2px dashed #e0e0e0;
  border-radius: 12px;
  padding: 2rem;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
}

.file-drop-zone:hover,
.file-drop-zone.drag-over {
  border-color: #667eea;
  background: #f8f9ff;
}

.file-input {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.drop-zone-content {
  pointer-events: none;
}

.upload-icon {
  font-size: 3rem;
  display: block;
  margin-bottom: 1rem;
}

.file-hint {
  color: #95a5a6;
  font-size: 0.85rem;
  margin-top: 0.5rem;
}

.selected-file {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: #f8f9ff;
  border-radius: 8px;
}

.file-icon {
  font-size: 2rem;
}

.file-name {
  flex: 1;
  color: #2c3e50;
  font-weight: 600;
}

.remove-file {
  background: #e74c3c;
  color: white;
  border: none;
  width: 24px;
  height: 24px;
  border-radius: 50%;
  cursor: pointer;
  transition: transform 0.3s;
}

.remove-file:hover {
  transform: scale(1.1);
}

.error-message {
  background: #ffe6e6;
  color: #e74c3c;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
}

.loading-section {
  text-align: center;
  padding: 2rem;
  color: #667eea;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(102, 126, 234, 0.2);
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.results-section {
  margin-top: 2rem;
  padding-top: 2rem;
  border-top: 2px solid #f0f0f0;
}

.results-title {
  font-size: 1.2rem;
  color: #2c3e50;
  margin-bottom: 1rem;
}

.result-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.result-item {
  padding: 1rem;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.result-item:hover {
  border-color: #667eea;
  background: #f8f9ff;
  transform: translateX(5px);
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  margin-bottom: 0.5rem;
}

.result-title {
  font-size: 1rem;
  font-weight: 600;
  color: #2c3e50;
  margin: 0;
  flex: 1;
}

.similarity-score {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0.3rem 0.8rem;
  border-radius: 20px;
  font-size: 0.85rem;
  font-weight: 700;
  white-space: nowrap;
}

.result-authors {
  color: #7f8c8d;
  font-size: 0.9rem;
  margin: 0;
}

.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  padding: 1.5rem 2rem;
  border-top: 1px solid #f0f0f0;
}

.cancel-button,
.submit-button {
  padding: 0.8rem 1.5rem;
  border-radius: 25px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  border: none;
}

.cancel-button {
  background: #f0f0f0;
  color: #7f8c8d;
}

.cancel-button:hover:not(:disabled) {
  background: #e0e0e0;
}

.submit-button {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.submit-button:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
}

.submit-button:disabled,
.cancel-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
