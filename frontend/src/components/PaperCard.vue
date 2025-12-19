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
        📅 {{ formatDate(paper.published_at) }}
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
  const authorList = authors.split(',').map(a => a.trim())
  if (authorList.length > 3) {
    return `${authorList.slice(0, 3).join(', ')} 외 ${authorList.length - 3}명`
  }
  return authorList.join(', ')
}

const truncateSummary = (summary) => {
  if (!summary) return ''
  return summary.length > 150 ? summary.substring(0, 150) + '...' : summary
}

const formatDate = (dateString) => {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('ko-KR', { 
    year: 'numeric', 
    month: 'long', 
    day: 'numeric' 
  })
}

const goToDetail = () => {
  router.push(`/paper/${props.paper.id}`)
}
</script>

<style scoped>
.paper-card {
  background: white;
  border-radius: 16px;
  padding: 1.5rem;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.paper-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 24px rgba(102, 126, 234, 0.2);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
  flex-wrap: wrap;
  gap: 0.5rem;
}

.category-badge {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 0.4rem 0.8rem;
  border-radius: 20px;
  font-size: 0.75rem;
  font-weight: 600;
  white-space: nowrap;
}

.topics {
  display: flex;
  gap: 0.4rem;
  flex-wrap: wrap;
}

.topic-tag {
  background: #f0f0f0;
  color: #666;
  padding: 0.3rem 0.6rem;
  border-radius: 12px;
  font-size: 0.7rem;
  font-weight: 500;
}

.paper-title {
  font-size: 1.2rem;
  font-weight: 700;
  color: #2c3e50;
  margin: 0.5rem 0;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.paper-authors {
  color: #7f8c8d;
  font-size: 0.9rem;
  margin: 0.5rem 0;
  font-style: italic;
}

.paper-summary {
  color: #555;
  font-size: 0.95rem;
  line-height: 1.6;
  margin: 1rem 0;
  flex-grow: 1;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
  padding-top: 1rem;
  border-top: 1px solid #f0f0f0;
}

.published-date {
  color: #95a5a6;
  font-size: 0.85rem;
}

.detail-button {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.detail-button:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

@media (max-width: 768px) {
  .paper-card {
    padding: 1rem;
  }

  .paper-title {
    font-size: 1.1rem;
  }
}
</style>
