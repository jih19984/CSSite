<template>
  <div class="recommendation-container">
    <header class="page-header">
      <h1 class="page-title">논문 추천</h1>
      <p class="page-subtitle">관심 있는 주제의 유튜브 영상이나 PDF를 업로드하여 관련 논문을 추천받으세요.</p>
    </header>

    <div class="input-section">
      <!-- YouTube Link Input -->
      <div class="input-card">
        <h3>YouTube 링크</h3>
        <div class="input-group">
          <input 
            v-model="youtubeLink" 
            type="text" 
            placeholder="YouTube 영상 링크를 입력하세요"
            class="url-input"
          />
          <button @click="submitYoutube" class="action-button" :disabled="!youtubeLink">
            분석 및 추천
          </button>
        </div>
      </div>

      <div class="divider">또는</div>

      <!-- PDF Upload -->
      <div class="input-card">
        <h3>PDF 업로드</h3>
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
            <span v-else class="file-name">{{ selectedFile.name }}</span>
          </div>
          <button v-if="selectedFile" @click="submitPdf" class="action-button mt-2">
            분석 및 추천
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const youtubeLink = ref('')
const selectedFile = ref(null)
const fileInput = ref(null)

const submitYoutube = () => {
  console.log('Submitting YouTube link:', youtubeLink.value)
  // TODO: Implement API call
}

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
  // TODO: Implement API call
}
</script>

<style scoped>
.recommendation-container {
  padding: 2rem;
  max-width: 800px;
  margin: 0 auto;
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
}

.input-card {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.input-card h3 {
  margin-bottom: 1rem;
  color: #2c3e50;
  font-size: 1.1rem;
}

.input-group {
  display: flex;
  gap: 1rem;
}

.url-input {
  flex: 1;
  padding: 0.75rem;
  border: 1px solid #dee2e6;
  border-radius: 6px;
  font-size: 1rem;
}

.action-button {
  padding: 0.75rem 1.5rem;
  background-color: #42b983;
  color: white;
  border: none;
  border-radius: 6px;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 0.2s;
}

.action-button:disabled {
  background-color: #a8d5c2;
  cursor: not-allowed;
}

.action-button:hover:not(:disabled) {
  background-color: #3aa876;
}

.divider {
  text-align: center;
  color: #adb5bd;
  font-weight: 500;
  position: relative;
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
  transition: border-color 0.2s;
}

.upload-area:hover {
  border-color: #42b983;
}

.upload-placeholder {
  color: #6c757d;
}

.file-name {
  color: #2c3e50;
  font-weight: 600;
}

.mt-2 {
  margin-top: 1rem;
}
</style>
