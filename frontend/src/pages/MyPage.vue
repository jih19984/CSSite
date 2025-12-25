<template>
  <div class="mypage-container">
    <header class="page-header" data-aos="fade-down">
      <h1 class="page-title gradient-text">마이페이지</h1>
    </header>
    
    <!-- User Profile Section -->
    <div class="profile-section" v-if="user" data-aos="fade-up">
      <div class="profile-card">
        <div class="profile-main">
          <img :src="user.picture || 'https://via.placeholder.com/80'" alt="Profile" class="profile-img">
          <div class="info-text">
            <h2>{{ user.name || '사용자' }}</h2>
            <p>{{ user.email }}</p>
          </div>
        </div>
        <button @click="handleLogout" class="logout-btn">
          <span>로그아웃</span>
        </button>
      </div>
    </div>
    
    <div v-else class="state-container">
      <div class="spinner"></div>
      <p>사용자 정보를 불러오는 중입니다...</p>
    </div>

    <!-- Tabs Navigation -->
    <div class="tabs-nav-wrapper" data-aos="fade-up" data-aos-delay="100">
      <div class="tabs-nav">
        <button 
          v-for="tab in tabs" 
          :key="tab.id"
          :class="['tab-btn', { active: currentTab === tab.id }]"
          @click="currentTab = tab.id"
        >
          {{ tab.label }}
        </button>
      </div>
    </div>

    <!-- Tab Content -->
    <div class="tab-content" data-aos="fade-up" data-aos-delay="200">
      <!-- Bookmarks Tab -->
      <div v-if="currentTab === 'bookmarks'" class="tab-pane">
        <div v-if="bookmarks.length > 0" class="list-grid">
          <div 
            v-for="paper in bookmarks" 
            :key="paper.id" 
            class="premium-list-item"
            @click="$router.push(`/paper/${paper.id}`)"
          >
            <div class="item-header">
              <span class="category-badge">{{ paper.category.code || paper.category }}</span>
              <span class="item-date">{{ formatDate(paper.published_at) }}</span>
            </div>
            <h3 class="item-title">{{ paper.title }}</h3>
            <p class="item-authors">{{ paper.authors }}</p>
            <div class="item-footer">
              <span class="detail-link">상세보기 →</span>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">
          <p>북마크한 논문이 없습니다.</p>
          <button @click="$router.push('/')" class="explore-btn">논문 탐색하기</button>
        </div>
      </div>

      <!-- My Reviews Tab -->
      <div v-if="currentTab === 'reviews'" class="tab-pane">
        <div v-if="myReviews.length > 0" class="list-grid">
          <div 
            v-for="review in myReviews" 
            :key="review.id" 
            class="premium-list-item review-item"
            @click="goToPaper(review)"
           >
            <div class="item-header">
              <div class="rating-badge small">★ {{ review.rating }}</div>
              <span class="item-date">{{ formatDate(review.created_at) }}</span>
            </div>
            <h3 class="item-title">{{ review.paper.title }}</h3>
            <p class="item-content">{{ review.content }}</p>
            <div class="item-footer">
              <span class="detail-link">논문으로 이동 →</span>
            </div>
          </div>
        </div>
        <div v-else class="empty-state">
          <p>작성한 코멘트가 없습니다.</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import * as authService from '@/services/authService'
import * as paperService from '@/services/paperService'
import AOS from 'aos'
import 'aos/dist/aos.css'

const router = useRouter()
const { user, logoutUser } = useAuth()

const tabs = [
  { id: 'bookmarks', label: '내 북마크' },
  { id: 'reviews', label: '내 리뷰' }
]
const currentTab = ref('bookmarks')

const bookmarks = ref([])
const myReviews = ref([])

onMounted(() => {
  AOS.init({ duration: 800 })
})

const handleLogout = async () => {
  await logoutUser()
  router.push('/')
}

const formatDate = (date) => {
    if (!date) return ''
    return new Date(date).toLocaleDateString('ko-KR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    })
}

const goToPaper = (review) => {
  if (review.paper && review.paper.id) {
    router.push(`/paper/${review.paper.id}`);
  } else if (review.paper_id) {
    router.push(`/paper/${review.paper_id}`);
  }
}

const fetchData = async () => {
  try {
    const [bookData, revData] = await Promise.all([
      paperService.getBookmarkedPapers(),
      authService.getMyReviews()
    ])
    
    if (bookData && bookData.results) {
        bookmarks.value = bookData.results
    } else {
        bookmarks.value = bookData || []
    }
    myReviews.value = revData || []
  } catch (e) {
    console.error("Failed to fetch mypage data", e)
  }
}

onMounted(async () => {
  if (!user.value) {
    try {
      const userData = await authService.getMe()
      user.value = userData
      await fetchData()
    } catch (e) {
      // router.push('/login')
    }
  } else {
    await fetchData()
  }
})
</script>

<style scoped>
.mypage-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 3rem 1rem;
  width: 100%;
}

.page-header {
  text-align: center;
  margin-bottom: 4rem;
}

.gradient-text {
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
  font-weight: 800;
  font-size: 3rem;
  letter-spacing: -2px;
  margin-bottom: 1rem;
}

.page-subtitle {
  color: #64748b;
  font-size: 1.1rem;
}

.profile-section {
  margin-bottom: 4rem;
}

.profile-card {
  background: #ffffff;
  padding: 2.5rem;
  border-radius: 24px;
  border: 1px solid #f1f5f9;
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.05);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 2rem;
}

.profile-main {
  display: flex;
  align-items: center;
  gap: 2rem;
}

.profile-img {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  border: 4px solid #f8fafc;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  object-fit: cover;
}

.info-text h2 {
  font-size: 1.75rem;
  font-weight: 800;
  color: #1e293b;
  margin-bottom: 0.5rem;
}

.info-text p {
  color: #64748b;
  font-size: 1.1rem;
}

.logout-btn {
  padding: 0.8rem 1.5rem;
  background: #fff;
  border: 1px solid #fee2e2;
  color: #ef4444;
  border-radius: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s ease;
}

.logout-btn:hover {
  background: #fef2f2;
  border-color: #fecaca;
  transform: translateY(-2px);
}

.tabs-nav-wrapper {
  margin-bottom: 3rem;
  display: flex;
  justify-content: center;
}

.tabs-nav {
  display: flex;
  background: #f1f5f9;
  padding: 0.4rem;
  border-radius: 14px;
  gap: 0.4rem;
}

.tab-btn {
  padding: 0.8rem 2rem;
  border: none;
  background: none;
  border-radius: 10px;
  font-size: 1rem;
  font-weight: 700;
  color: #64748b;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

.tab-btn.active {
  background: #ffffff;
  color: #1e293b;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.list-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 2rem;
}

.premium-list-item {
  background: #ffffff;
  padding: 2rem;
  border-radius: 20px;
  border: 1px solid #f1f5f9;
  cursor: pointer;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
  display: flex;
  flex-direction: column;
  height: 100%;
}

.premium-list-item:hover {
  transform: translateY(-8px);
  box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.05);
  border-color: #3b82f6;
}

.item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
}

.category-badge {
  background: #f0f7ff;
  color: #1d4ed8;
  padding: 0.35rem 0.75rem;
  border-radius: 6px;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
}

.rating-badge.small {
  background: #fefce8;
  color: #a16207;
  padding: 0.25rem 0.6rem;
  border-radius: 6px;
  font-size: 0.85rem;
  font-weight: 800;
}

.item-date {
  font-size: 0.85rem;
  color: #94a3b8;
  font-weight: 500;
}

.item-title {
  font-size: 1.25rem;
  font-weight: 800;
  color: #1e293b;
  margin-bottom: 0.75rem;
  line-height: 1.4;
}

.item-authors, .item-content {
  color: #475569;
  font-size: 0.95rem;
  line-height: 1.6;
  margin-bottom: 1.5rem;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-footer {
  margin-top: auto;
  padding-top: 1.25rem;
  border-top: 1px solid #f1f5f9;
}

.detail-link {
  color: #3a7bd5;
  font-weight: 700;
  font-size: 0.9rem;
}

.empty-state {
  text-align: center;
  padding: 6rem 2rem;
  background: #f8fafc;
  border-radius: 24px;
  color: #64748b;
  border: 2px dashed #e2e8f0;
}

.explore-btn {
  margin-top: 1.5rem;
  padding: 0.8rem 1.8rem;
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  color: white;
  border: none;
  border-radius: 12px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.3s;
}

.explore-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 15px -3px rgba(58, 123, 213, 0.3);
}

.state-container {
  text-align: center;
  padding: 4rem;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f1f5f9;
  border-top-color: #3182ce;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin { to { transform: rotate(360deg); } }

@media (max-width: 768px) {
  .profile-card {
    flex-direction: column;
    text-align: center;
    padding: 2rem;
  }
  .profile-main {
    flex-direction: column;
    gap: 1rem;
  }
}
</style>

