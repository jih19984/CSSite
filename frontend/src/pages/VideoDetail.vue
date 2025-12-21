<template>
  <div class="video-detail-page">
    <div class="container">
      <!-- 로딩 -->
      <div v-if="isLoading" class="loading">
        <p>로딩 중...</p>
      </div>

      <!-- 비디오 상세 -->
      <div v-else-if="currentVideo" class="video-detail">
        <div class="video-player">
          <iframe
            :src="`https://www.youtube.com/embed/${currentVideo.youtube_id}`"
            frameborder="0"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowfullscreen
          ></iframe>
        </div>

        <div class="video-info">
          <h1>{{ currentVideo.title }}</h1>
          <div class="meta">
            <span class="channel">{{ currentVideo.channel }}</span>
            <span class="date" v-if="currentVideo.published_at">
              {{ formatDate(currentVideo.published_at) }}
            </span>
          </div>
          <p class="description">{{ currentVideo.description }}</p>
        </div>

        <!-- 자막 섹션 -->
        <div v-if="currentVideo.transcript" class="transcript-section">
          <h2>📝 자막</h2>
          <div class="transcript-content">
            {{ currentVideo.transcript.raw_transcript }}
          </div>
        </div>

        <!-- 에러 -->
        <div v-if="error" class="error">
          {{ error }}
        </div>
      </div>

      <!-- 비디오 없음 -->
      <div v-else class="not-found">
        <p>비디오를 찾을 수 없습니다</p>
        <router-link to="/videos" class="btn-primary">
          목록으로 돌아가기
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useVideos } from '@/composables/useVideos'

const route = useRoute()
const { currentVideo, isLoading, error, fetchVideoDetail } = useVideos()

onMounted(async () => {
  const id = route.params.id
  await fetchVideoDetail(id)
})

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}
</script>

<style scoped>
.video-detail-page {
  padding: 2rem 0;
  min-height: 100vh;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 2rem;
}

.loading,
.not-found {
  text-align: center;
  padding: 3rem;
  color: #6c757d;
}

.not-found .btn-primary {
  display: inline-block;
  margin-top: 1rem;
  padding: 0.75rem 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  text-decoration: none;
  border-radius: 8px;
  font-weight: 600;
}

.video-detail {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.video-player {
  position: relative;
  width: 100%;
  padding-top: 56.25%; /* 16:9 */
  background: #000;
}

.video-player iframe {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
}

.video-info {
  padding: 2rem;
}

.video-info h1 {
  font-size: 1.75rem;
  margin-bottom: 1rem;
  color: #2c3e50;
}

.meta {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
  font-size: 0.875rem;
  color: #6c757d;
}

.description {
  color: #495057;
  line-height: 1.6;
  white-space: pre-wrap;
}

.transcript-section {
  padding: 2rem;
  border-top: 1px solid #eee;
}

.transcript-section h2 {
  font-size: 1.25rem;
  margin-bottom: 1rem;
  color: #2c3e50;
}

.transcript-content {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 8px;
  color: #495057;
  line-height: 1.8;
  max-height: 400px;
  overflow-y: auto;
}

.error {
  padding: 1rem;
  margin: 1rem 2rem;
  background: #f8d7da;
  color: #721c24;
  border-radius: 8px;
}
</style>
