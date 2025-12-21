<template>
  <div class="videos-page">
    <div class="container">
      <div class="page-header">
        <h1>📹 YouTube 비디오</h1>
        <button class="btn-primary" @click="showAddModal = true">
          + 비디오 추가
        </button>
      </div>

      <!-- 로딩 -->
      <div v-if="isLoading" class="loading">
        <p>로딩 중...</p>
      </div>

      <!-- 에러 -->
      <div v-if="error" class="error">
        {{ error }}
      </div>

      <!-- 비디오 목록 -->
      <div v-if="!isLoading && videos.length > 0" class="videos-grid">
        <div 
          v-for="video in videos" 
          :key="video.id"
          class="video-card"
          @click="goToDetail(video.id)"
        >
          <div class="video-thumbnail">
            <img 
              :src="video.thumbnail_url || getYouTubeThumbnail(video.youtube_id)" 
              :alt="video.title"
            />
            <div class="play-overlay">
              <svg width="64" height="64" viewBox="0 0 24 24" fill="white">
                <path d="M8 5v14l11-7z"/>
              </svg>
            </div>
          </div>
          <div class="video-info">
            <h3>{{ video.title }}</h3>
            <p class="channel">{{ video.channel }}</p>
            <p class="duration" v-if="video.duration">
              {{ formatDuration(video.duration) }}
            </p>
          </div>
        </div>
      </div>

      <!-- 비어있음 -->
      <div v-if="!isLoading && videos.length === 0" class="empty">
        <p>등록된 비디오가 없습니다</p>
      </div>
    </div>

    <!-- 비디오 추가 모달 -->
    <div v-if="showAddModal" class="modal-overlay" @click="showAddModal = false">
      <div class="modal-content" @click.stop>
        <h2>YouTube 비디오 추가</h2>
        <form @submit.prevent="handleAddVideo">
          <div class="form-group">
            <label>YouTube URL</label>
            <input 
              v-model="videoUrl" 
              type="url" 
              placeholder="https://www.youtube.com/watch?v=..."
              required
            />
          </div>
          <div class="form-group">
            <label>자막 언어</label>
            <select v-model="language">
              <option value="en">English</option>
              <option value="ko">Korean</option>
            </select>
          </div>
          <div class="modal-actions">
            <button type="button" class="btn-secondary" @click="showAddModal = false">
              취소
            </button>
            <button type="submit" class="btn-primary" :disabled="isAdding">
              {{ isAdding ? '추가 중...' : '추가' }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useVideos } from '@/composables/useVideos'

const router = useRouter()
const { videos, isLoading, error, fetchVideos, createVideo } = useVideos()

const showAddModal = ref(false)
const videoUrl = ref('')
const language = ref('en')
const isAdding = ref(false)

onMounted(async () => {
  await fetchVideos()
})

const handleAddVideo = async () => {
  isAdding.value = true
  try {
    console.log('비디오 추가 요청:', { url: videoUrl.value, language: language.value })
    const data = await createVideo({
      url: videoUrl.value,
      language: language.value
    })
    console.log('비디오 생성 응답:', data)
    
    showAddModal.value = false
    videoUrl.value = ''
    await fetchVideos()
    
    // 생성된 비디오의 ID 가져오기 (video 객체 안에 있을 수 있음)
    const videoId = data.video?.id || data.id
    console.log('추출된 비디오 ID:', videoId)
    
    // 자막 추출 실패 경고
    if (data.detail && data.detail.includes('자막 추출 실패')) {
      alert('⚠️ ' + data.detail + '\n\n비디오는 정상적으로 등록되었습니다.')
    }
    
    if (videoId) {
      router.push({ name: 'VideoDetail', params: { id: videoId } })
    } else {
      alert('비디오가 생성되었지만 ID를 찾을 수 없습니다.')
    }
  } catch (err) {
    console.error('비디오 추가 오류:', err)
    console.error('에러 응답:', err.response)
    const errorMsg = err.response?.data?.detail 
      || err.response?.data?.message 
      || err.response?.data?.error
      || err.message 
      || '알 수 없는 오류가 발생했습니다'
    alert('비디오 추가 실패: ' + errorMsg)
  } finally {
    isAdding.value = false
  }
}

const goToDetail = (id) => {
  router.push({ name: 'VideoDetail', params: { id } })
}

const getYouTubeThumbnail = (youtubeId) => {
  return `https://img.youtube.com/vi/${youtubeId}/maxresdefault.jpg`
}

const formatDuration = (seconds) => {
  const hours = Math.floor(seconds / 3600)
  const minutes = Math.floor((seconds % 3600) / 60)
  const secs = seconds % 60
  if (hours > 0) {
    return `${hours}:${String(minutes).padStart(2, '0')}:${String(secs).padStart(2, '0')}`
  }
  return `${minutes}:${String(secs).padStart(2, '0')}`
}
</script>

<style scoped>
.videos-page {
  padding: 2rem 0;
  min-height: 100vh;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.page-header h1 {
  font-size: 2rem;
  color: #2c3e50;
}

.btn-primary {
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: transform 0.2s;
}

.btn-primary:hover {
  transform: translateY(-2px);
}

.btn-primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.btn-secondary {
  padding: 0.75rem 1.5rem;
  background: #6c757d;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}

.videos-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 2rem;
}

.video-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
}

.video-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
}

.video-thumbnail {
  position: relative;
  width: 100%;
  padding-top: 56.25%; /* 16:9 */
  background: #000;
  overflow: hidden;
}

.video-thumbnail img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.play-overlay {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  opacity: 0;
  transition: opacity 0.2s;
}

.video-card:hover .play-overlay {
  opacity: 0.9;
}

.video-info {
  padding: 1rem;
}

.video-info h3 {
  font-size: 1rem;
  margin-bottom: 0.5rem;
  color: #2c3e50;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.video-info .channel {
  font-size: 0.875rem;
  color: #6c757d;
  margin-bottom: 0.25rem;
}

.video-info .duration {
  font-size: 0.75rem;
  color: #999;
}

.loading, .error, .empty {
  text-align: center;
  padding: 3rem;
  color: #6c757d;
}

.error {
  color: #dc3545;
}

/* Modal */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 2rem;
  border-radius: 12px;
  max-width: 500px;
  width: 90%;
}

.modal-content h2 {
  margin-bottom: 1.5rem;
  color: #2c3e50;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #2c3e50;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 1rem;
}

.modal-actions {
  display: flex;
  gap: 1rem;
  justify-content: flex-end;
}
</style>
