<template>
  <div class="paper-detail-container" v-if="paper">
    <button @click="$router.back()" class="back-btn">← 돌아가기</button>
    
    <div class="paper-header">
      <div class="tags">
        <span class="category">{{ paper.category }}</span>
      </div>
      <h1 class="title">{{ paper.title }}</h1>
      <p class="authors">{{ paper.authors }}</p>
      <div class="meta">
        <span>{{ formatDate(paper.published_at) }}</span>
        <a :href="paper.url" target="_blank" class="arxiv-link">arXiv 원문 보기</a>
      </div>
    </div>

    <div class="section">
      <h2>Abstract</h2>
      <p class="abstract">{{ paper.summary }}</p>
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
import { ref, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import * as paperService from '@/services/paperService'

const route = useRoute()
const paper = ref(null)
const recommendations = ref([])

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
  color: #42b883;
  font-weight: 600;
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
  font-size: 1.1rem;
}

.rec-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 1rem;
}

.rec-card {
  padding: 1rem;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.rec-card:hover {
  border-color: #42b883;
  transform: translateY(-2px);
}

.rec-card h4 {
  margin: 0 0 0.5rem 0;
  font-size: 1rem;
}

.rec-card p {
  margin: 0;
  font-size: 0.8rem;
  color: #6c757d;
}

.loading {
  display: flex;
  justify-content: center;
  padding: 4rem;
}
</style>
