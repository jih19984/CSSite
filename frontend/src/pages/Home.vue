<template>
  <div class="home-container">
    <!-- Filter & Search Section -->
    <div class="filter-section">
      <div class="search-bar">
        <input 
          v-model="searchQuery"
          type="text"
          placeholder="논문 제목, 저자, 키워드로 검색..."
          @input="handleSearch"
          class="search-input"
        />
        <span class="search-icon">🔍</span>
      </div>

      <div class="filters">
        <select v-model="selectedCategory" @change="applyFilters" class="filter-select">
          <option value="">모든 카테고리</option>
          <option value="cs.AI">AI</option>
          <option value="cs.CL">Computational Linguistics</option>
          <option value="cs.CV">Computer Vision</option>
          <option value="cs.LG">Machine Learning</option>
          <option value="cs.NE">Neural Networks</option>
        </select>

        <select v-model="sortBy" @change="applyFilters" class="filter-select">
          <option value="-published_at">최신순</option>
          <option value="published_at">오래된순</option>
          <option value="-created_at">등록순</option>
        </select>
      </div>
    </div>

    <!-- Loading State -->
    <div v-if="isLoading" class="loading-container">
      <div class="spinner-large"></div>
      <p>논문을 불러오는 중...</p>
    </div>

    <!-- Error State -->
    <div v-else-if="error" class="error-container">
      <span class="error-icon">⚠️</span>
      <p>{{ error }}</p>
      <button @click="fetchPapers" class="retry-button">다시 시도</button>
    </div>

    <!-- Empty State -->
    <div v-else-if="papers.length === 0" class="empty-container">
      <span class="empty-icon">📄</span>
      <p>검색 결과가 없습니다</p>
      <button @click="resetFilters" class="reset-button">필터 초기화</button>
    </div>

    <!-- Papers Grid -->
    <div v-else class="papers-grid">
      <PaperCard 
        v-for="paper in papers" 
        :key="paper.id" 
        :paper="paper"
      />
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="pagination">
      <button 
        @click="goToPage(currentPage - 1)"
        :disabled="currentPage === 1"
        class="pagination-button"
      >
        ← 이전
      </button>
      
      <div class="page-numbers">
        <button 
          v-for="page in displayPages"
          :key="page"
          @click="goToPage(page)"
          :class="['page-number', { active: page === currentPage }]"
        >
          {{ page }}
        </button>
      </div>

      <button 
        @click="goToPage(currentPage + 1)"
        :disabled="currentPage === totalPages"
        class="pagination-button"
      >
        다음 →
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import PaperCard from '@/components/PaperCard.vue'
import { getPapers } from '@/services/paperService'

const papers = ref([])
const isLoading = ref(false)
const error = ref('')
const searchQuery = ref('')
const selectedCategory = ref('')
const sortBy = ref('-published_at')
const currentPage = ref(1)
const totalPages = ref(1)
const totalCount = ref(0)

let searchTimeout = null

const displayPages = computed(() => {
  const pages = []
  const maxVisible = 5
  let start = Math.max(1, currentPage.value - 2)
  let end = Math.min(totalPages.value, start + maxVisible - 1)
  
  if (end - start < maxVisible - 1) {
    start = Math.max(1, end - maxVisible + 1)
  }
  
  for (let i = start; i <= end; i++) {
    pages.push(i)
  }
  return pages
})

const fetchPapers = async () => {
  isLoading.value = true
  error.value = ''
  
  try {
    const params = {
      page: currentPage.value,
      ordering: sortBy.value
    }
    
    if (selectedCategory.value) {
      params.category = selectedCategory.value
    }
    
    if (searchQuery.value.trim()) {
      params.search = searchQuery.value.trim()
    }
    
    const response = await getPapers(params)
    papers.value = response.results || []
    totalCount.value = response.count || 0
    
    // Calculate total pages (assuming 10 items per page)
    const pageSize = 10
    totalPages.value = Math.ceil(totalCount.value / pageSize)
    
  } catch (err) {
    error.value = '논문 목록을 불러오는데 실패했습니다'
    console.error('Failed to fetch papers:', err)
  } finally {
    isLoading.value = false
  }
}

const applyFilters = () => {
  currentPage.value = 1
  fetchPapers()
}

const handleSearch = () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    applyFilters()
  }, 500)
}

const resetFilters = () => {
  searchQuery.value = ''
  selectedCategory.value = ''
  sortBy.value = '-published_at'
  currentPage.value = 1
  fetchPapers()
}

const goToPage = (page) => {
  if (page >= 1 && page <= totalPages.value) {
    currentPage.value = page
    fetchPapers()
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
}

onMounted(() => {
  fetchPapers()
})
</script>

<style scoped>
.home-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 2rem;
}

/* Filter Section */
.filter-section {
  background: white;
  padding: 2rem;
  border-radius: 20px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-bottom: 2rem;
}

.search-bar {
  position: relative;
  margin-bottom: 1.5rem;
}

.search-input {
  width: 100%;
  padding: 1rem 3rem 1rem 1.5rem;
  border: 2px solid #e0e0e0;
  border-radius: 50px;
  font-size: 1rem;
  transition: all 0.3s;
}

.search-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}

.search-icon {
  position: absolute;
  right: 1.5rem;
  top: 50%;
  transform: translateY(-50%);
  font-size: 1.3rem;
  pointer-events: none;
}

.filters {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.filter-select {
  flex: 1;
  min-width: 200px;
  padding: 0.8rem 1rem;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  font-size: 1rem;
  background: white;
  cursor: pointer;
  transition: all 0.3s;
}

.filter-select:focus {
  outline: none;
  border-color: #667eea;
}

/* Loading, Error, Empty States */
.loading-container,
.error-container,
.empty-container {
  text-align: center;
  padding: 4rem 2rem;
}

.spinner-large {
  width: 60px;
  height: 60px;
  border: 5px solid rgba(102, 126, 234, 0.2);
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error-icon,
.empty-icon {
  font-size: 4rem;
  display: block;
  margin-bottom: 1rem;
}

.retry-button,
.reset-button {
  margin-top: 1rem;
  padding: 0.8rem 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 25px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.retry-button:hover,
.reset-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.3);
}

/* Papers Grid */
.papers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 2rem;
  margin-bottom: 3rem;
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 3rem;
}

.pagination-button {
  padding: 0.8rem 1.5rem;
  background: white;
  border: 2px solid #e0e0e0;
  border-radius: 25px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.pagination-button:hover:not(:disabled) {
  border-color: #667eea;
  color: #667eea;
}

.pagination-button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-numbers {
  display: flex;
  gap: 0.5rem;
}

.page-number {
  width: 40px;
  height: 40px;
  border: 2px solid #e0e0e0;
  background: white;
  border-radius: 50%;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.page-number:hover {
  border-color: #667eea;
  color: #667eea;
}

.page-number.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-color: transparent;
}

/* Responsive */
@media (max-width: 768px) {
  .home-container {
    padding: 1rem;
  }

  .papers-grid {
    grid-template-columns: 1fr;
    gap: 1.5rem;
  }

  .filters {
    flex-direction: column;
  }

  .filter-select {
    width: 100%;
  }

  .page-numbers {
    display: none;
  }
}
</style>
