<template>
  <div class="home-container">
    <header class="page-header">
      <h1 class="page-title">논문 검색</h1>
      <div class="search-bar">
        <input 
          v-model="searchQuery"
          type="text"
          placeholder="논문 제목, 저자, 키워드로 검색..."
          @input="handleSearch"
          class="search-input"
        />
      </div>
    </header>

    <!-- Filter Section -->
    <div class="filter-section">
      <select v-model="selectedCategory" @change="applyFilters" class="filter-select">
        <option value="">모든 카테고리</option>
        <option value="cs.AI">Artificial Intelligence</option>
        <option value="cs.CL">Computation and Language</option>
        <option value="cs.CV">Computer Vision</option>
        <option value="cs.LG">Machine Learning</option>
        <option value="cs.NE">Neural and Evolutionary Computing</option>
        <option value="cs.IR">Information Retrieval</option>
        <option value="cs.DS">Data Structures and Algorithms</option>
        <option value="cs.HC">Human-Computer Interaction</option>
        <option value="cs.DB">Databases</option>
        <option value="cs.DC">Distributed, Parallel, and Cluster Computing</option>
      </select>

      <select v-model="sortBy" @change="applyFilters" class="filter-select">
        <option value="-published_at">최신순</option>
        <option value="published_at">오래된순</option>
        <option value="-created_at">등록순</option>
      </select>
    </div>

    <!-- Content -->
    <div class="content-area">
      <!-- Loading State -->
      <div v-if="isLoading" class="loading-container">
        <div class="spinner"></div>
        <p>논문을 불러오는 중...</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="error-container">
        <p>{{ error }}</p>
        <button @click="fetchPapers" class="retry-button">다시 시도</button>
      </div>

      <!-- Empty State -->
      <div v-else-if="papers.length === 0" class="empty-container">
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
          ←
        </button>
        
        <span class="page-info">{{ currentPage }} / {{ totalPages }}</span>

        <button 
          @click="goToPage(currentPage + 1)"
          :disabled="currentPage === totalPages"
          class="pagination-button"
        >
          →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import PaperCard from '@/components/PaperCard.vue'
import { usePapers } from '@/composables/usePapers'

const { papers, isLoading, error, fetchPapers, pagination } = usePapers()

const searchQuery = ref('')
const selectedCategory = ref('')
const sortBy = ref('-published_at')

const currentPage = computed(() => pagination.value.page)
const totalPages = computed(() => pagination.value.totalPages)

let searchTimeout = null

const handleSearch = () => {
  if (searchTimeout) clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    applyFilters()
  }, 500)
}

const applyFilters = () => {
  fetchPapers({
    search: searchQuery.value,
    category: selectedCategory.value,
    ordering: sortBy.value,
    page: 1
  })
}

const resetFilters = () => {
  searchQuery.value = ''
  selectedCategory.value = ''
  sortBy.value = '-published_at'
  applyFilters()
}

const goToPage = (page) => {
  fetchPapers({
    search: searchQuery.value,
    category: selectedCategory.value,
    ordering: sortBy.value,
    page: page
  })
}

onMounted(() => {
  fetchPapers()
})
</script>

<style scoped>
.home-container {
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 2rem;
}

.page-title {
  font-size: 1.8rem;
  font-weight: 700;
  margin-bottom: 1rem;
  color: #2c3e50;
}

.search-bar {
  width: 100%;
  max-width: 600px;
}

.search-input {
  width: 100%;
  padding: 1rem 1.5rem;
  border: 1px solid #e9ecef;
  border-radius: 12px;
  font-size: 1rem;
  background-color: #f8f9fa;
  transition: all 0.2s;
}

.search-input:focus {
  outline: none;
  border-color: #42b883;
  background-color: #fff;
  box-shadow: 0 0 0 3px rgba(66, 184, 131, 0.1);
}

.filter-section {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.filter-select {
  padding: 0.5rem 1rem;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  background-color: #fff;
  font-size: 0.9rem;
  color: #495057;
  cursor: pointer;
}

.papers-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.loading-container, .error-container, .empty-container {
  text-align: center;
  padding: 4rem 0;
  color: #6c757d;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
}

.pagination-button {
  padding: 0.5rem 1rem;
  border: 1px solid #e9ecef;
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
}

.pagination-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-info {
  font-weight: 600;
  color: #495057;
}
</style>
