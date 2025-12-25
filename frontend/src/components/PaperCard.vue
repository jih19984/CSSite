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
      <div class="meta-info">
        <span class="published-date">
          {{ formatDate(paper.published_at) }}
        </span>
        <span v-if="paper.review_count > 0" class="review-count">
          <svg viewBox="0 0 24 24" width="14" height="14" stroke="currentColor" stroke-width="2" fill="none">
            <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
          </svg>
          {{ paper.review_count }}
        </span>
      </div>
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
  background: #ffffff;
  border: 1px solid #f1f5f9;
  border-radius: 20px;
  padding: 1.75rem;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  height: 100%;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.02), 0 2px 4px -1px rgba(0, 0, 0, 0.01);
}

.paper-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.05), 0 10px 10px -5px rgba(0, 0, 0, 0.02);
  border-color: #3b82f6;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1.25rem;
}

.category-badge {
  background: #f0f7ff;
  color: #1d4ed8;
  padding: 0.35rem 0.85rem;
  border-radius: 8px;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.topics {
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}

.topic-tag {
  color: #94a3b8;
  font-size: 0.75rem;
  font-weight: 500;
}

.paper-title {
  font-size: 1.25rem;
  font-weight: 800;
  margin-bottom: 0.75rem;
  color: #1e293b;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.paper-authors {
  font-size: 0.95rem;
  color: #64748b;
  margin-bottom: 1.25rem;
  font-weight: 500;
}

.paper-summary {
  font-size: 0.95rem;
  color: #475569;
  margin-bottom: auto;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-footer {
  margin-top: 2rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 1.25rem;
  border-top: 1px solid #f1f5f9;
}

.meta-info {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.published-date {
  font-size: 0.85rem;
  color: #94a3b8;
  font-weight: 500;
}

.review-count {
  display: flex;
  align-items: center;
  gap: 0.25rem;
  font-size: 0.85rem;
  color: #3b82f6;
  font-weight: 700;
}

.detail-button {
  background: transparent;
  border: none;
  color: #3a7bd5;
  font-weight: 700;
  font-size: 0.95rem;
  cursor: pointer;
  padding: 0;
  transition: all 0.2s;
}

.detail-button:hover {
  color: #1e293b;
  transform: translateX(3px);
}
</style>
