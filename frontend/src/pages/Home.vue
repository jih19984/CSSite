<template>
  <div class="home-container">
    <header class="page-header" data-aos="fade-down">
      <h1 class="page-title gradient-text">논문 검색</h1>
      <div class="search-bar">
        <input 
          v-model="searchQuery"
          type="text"
          placeholder="제목, 저자, 키워드를 검색해 보세요"
          @input="handleSearch"
          class="search-input"
        />
      </div>
    </header>

    <!-- Filter Section -->
    <div class="filter-section" data-aos="fade-up">
      <div class="filter-group">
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
          <option value="-review_count">댓글 많은 순</option>
          <option value="-created_at">등록순</option>
        </select>
      </div>
    </div>

    <!-- Content -->
    <div class="content-area">
      <!-- Loading State -->
      <div v-if="isLoading" class="state-container">
        <div class="spinner"></div>
        <p>최신 연구물을 불러오는 중입니다.</p>
      </div>

      <!-- Error State -->
      <div v-else-if="error" class="state-container">
        <p class="error-text">정보를 불러오는 도중 문제가 발생했습니다.</p>
        <button @click="fetchPapers" class="retry-button">다시 시도</button>
      </div>

      <!-- Empty State -->
      <div v-else-if="papers.length === 0" class="state-container">
        <p>검색 결과가 존재하지 않습니다.</p>
        <button @click="resetFilters" class="reset-link">검색 옵션 초기화</button>
      </div>

      <!-- Papers Grid -->
      <div v-else class="papers-grid" data-aos="fade-up">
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
          이전
        </button>
        
        <div class="page-indicator">
          <span class="current">{{ currentPage }}</span>
          <span class="separator">/</span>
          <span class="total">{{ totalPages }}</span>
        </div>

        <button 
          @click="goToPage(currentPage + 1)"
          :disabled="currentPage === totalPages"
          class="pagination-button"
        >
          다음
        </button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import PaperCard from '@/components/PaperCard.vue'
import { usePapers } from '@/composables/usePapers'
import AOS from 'aos'
import 'aos/dist/aos.css'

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
    page: 1,
    page_size: 21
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
    page: page,
    page_size: 21
  })
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

onMounted(() => {
  fetchPapers({ page_size: 21 })
  AOS.init({ duration: 800 })
})
</script>

<style scoped>
.home-container {
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
}

.page-header {
  margin-bottom: 3rem;
}

.gradient-text {
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-weight: 800;
  font-size: 2.5rem;
  margin-bottom: 1.5rem;
  letter-spacing: -1px;
}

.search-bar {
  width: 100%;
  max-width: 500px;
}

.search-input {
  width: 100%;
  padding: 1rem 1.25rem;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  font-size: 1rem;
  background-color: #ffffff;
  transition: all 0.3s ease;
  color: #1e293b;
}

.search-input:focus {
  outline: none;
  border-color: #3b82f6;
  box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.08);
}

.filter-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2.5rem;
}

.filter-group {
  display: flex;
  gap: 1rem;
}

.filter-select {
  padding: 0.75rem 1.25rem;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  background-color: #ffffff;
  font-size: 0.95rem;
  color: #475569;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.filter-select:hover {
  border-color: #cbd5e1;
}

.papers-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
  margin-bottom: 4rem;
}

@media (max-width: 1024px) {
  .papers-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 640px) {
  .papers-grid {
    grid-template-columns: 1fr;
  }
}

.state-container {
  text-align: center;
  padding: 8rem 0;
  color: #64748b;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f1f5f9;
  border-top-color: #3a7bd5;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.retry-button {
  margin-top: 1.5rem;
  padding: 0.75rem 1.5rem;
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  color: white;
  border: none;
  border-radius: 10px;
  font-weight: 700;
  cursor: pointer;
}

.reset-link {
  margin-top: 1rem;
  padding: 0;
  background: none;
  border: none;
  color: #3a7bd5;
  font-weight: 600;
  cursor: pointer;
  text-decoration: underline;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 2rem;
  margin-top: 2rem;
  padding-bottom: 4rem;
}

.pagination-button {
  padding: 0.75rem 1.5rem;
  border: 1px solid #e2e8f0;
  border-radius: 10px;
  background: #ffffff;
  color: #1e293b;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.2s;
}

.pagination-button:hover:not(:disabled) {
  background-color: #f8fafc;
  border-color: #cbd5e1;
}

.pagination-button:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.page-indicator {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 700;
  font-size: 1.1rem;
}

.current {
  color: #3a7bd5;
}

.separator {
  color: #cbd5e1;
}

.total {
  color: #94a3b8;
}

@media (max-width: 640px) {
  .filter-section {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
}
</style>
