<template>
  <div class="paper-card" @click="goToDetail">
    <div class="card-header">
      <span class="category-badge">{{ paper.category }}</span>
      <div class="topics">
        <span v-for="topic in displayTopics" :key="topic" class="topic-tag">
          {{ topic }}
        </span>
      </div>
    </div>
    
    <h3 class="paper-title">{{ paper.title }}</h3>
    
    <p class="paper-authors">{{ formatAuthors(paper.authors) }}</p>
    
    <p class="paper-summary">{{ truncateSummary(paper.summary) }}</p>
    
    <div class="card-footer">
      <span class="published-date">
        <!--날짜 format design 추가하면 좋을듯--> 
        {{ formatDate(paper.published_at) }}
      </span>
      <button class="detail-button" @click.stop="goToDetail">
        상세보기 →
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const props = defineProps({
  paper: {
    type: Object,
    required: true
  }
})

const router = useRouter()

const displayTopics = computed(() => {
  if (Array.isArray(props.paper.topics)) {
    return props.paper.topics.slice(0, 3)
  }
  return []
})

const formatAuthors = (authors) => {
  if (!authors) return ''
  return authors.length > 50 ? authors.substring(0, 50) + '...' : authors
}

const truncateSummary = (summary) => {
  if (!summary) return ''
  return summary.length > 150 ? summary.substring(0, 150) + '...' : summary
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  return new Date(dateString).toLocaleDateString()
}

const goToDetail = () => {
  router.push(`/paper/${props.paper.id}`)
}
</script>

<style scoped>
.paper-card {
  background: white;
  border: 1px solid #e9ecef;
  border-radius: 12px;
  padding: 1.5rem;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.paper-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  border-color: #42b883;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.category-badge {
  background: #e6f4ea;
  color: #1e7e34;
  padding: 0.25rem 0.75rem;
  border-radius: 20px;
  font-size: 0.8rem;
  font-weight: 600;
}

.topics {
  display: flex;
  gap: 0.5rem;
}

.topic-tag {
  background: #f8f9fa;
  color: #6c757d;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
}

.paper-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin-bottom: 0.5rem;
  color: #2c3e50;
  line-height: 1.4;
}

.paper-authors {
  font-size: 0.9rem;
  color: #6c757d;
  margin-bottom: 1rem;
}

.paper-summary {
  font-size: 0.9rem;
  color: #495057;
  margin-bottom: auto;
  line-height: 1.5;
}

.card-footer {
  margin-top: 1.5rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 1rem;
  border-top: 1px solid #f1f3f5;
}

.published-date {
  font-size: 0.85rem;
  color: #adb5bd;
}

.detail-button {
  background: transparent;
  border: none;
  color: #42b883;
  font-weight: 600;
  font-size: 0.9rem;
  cursor: pointer;
  padding: 0;
}

.detail-button:hover {
  text-decoration: underline;
}
</style>
