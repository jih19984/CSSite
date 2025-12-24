<template>
  <div class="mypage-container">
    <h1>마이페이지</h1>
    
    <!-- User Profile Section -->
    <div class="user-info" v-if="user">
      <img :src="user.picture || 'https://via.placeholder.com/80'" alt="Profile" class="profile-img">
      <div class="info-text">
        <h2>{{ user.name || '사용자' }}</h2>
        <p>{{ user.email }}</p>
      </div>
      <button @click="handleLogout" class="logout-btn">로그아웃</button>
    </div>
    <div v-else class="loading">
      <p>사용자 정보를 불러오는 중...</p>
    </div>

    <!-- Tabs Navigation -->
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

    <!-- Tab Content -->
    <div class="tab-content">
      
      <!-- 1. Activity History Tab -->
      <div v-if="currentTab === 'activity'" class="tab-pane">
         <div v-if="activities.length > 0" class="activity-list">
           <!-- Simplified Activity Item -->
           <div v-for="item in activities" :key="item.id" class="list-item">
             <div class="item-header">
               <span class="type-badge">{{ item.activity_type_display }}</span>
               <span class="date">{{ formatDate(item.created_at) }}</span>
             </div>
             <p class="description">{{ item.description }}</p>
           </div>
         </div>
         <p v-else class="empty-state">최근 활동 기록이 없습니다.</p>
      </div>

      <!-- 2. Bookmarks Tab -->
      <div v-if="currentTab === 'bookmarks'" class="tab-pane">
        <div v-if="bookmarks.length > 0" class="paper-list">
          <div 
            v-for="paper in bookmarks" 
            :key="paper.id" 
            class="paper-card"
            @click="$router.push(`/paper/${paper.id}`)"
          >
            <h3>{{ paper.title }}</h3>
            <p class="paper-authors">{{ paper.authors }}</p>
            <div class="paper-tags">
               <span class="tag">{{ paper.category.name }}</span>
               <span class="date">{{ formatDate(paper.published_at) }}</span>
            </div>
          </div>
        </div>
        <p v-else class="empty-state">북마크한 논문이 없습니다.</p>
      </div>

      <!-- 3. My Reviews Tab -->
      <div v-if="currentTab === 'reviews'" class="tab-pane">
        <div v-if="myReviews.length > 0" class="review-list">
          <div 
            v-for="review in myReviews" 
            :key="review.id" 
            class="review-card"
            @click="$router.push(`/paper/${review.paper.id}`)"
          >
            <div class="review-header">
              <span class="paper-title-sm">{{ review.paper.title }}</span>
              <span class="rating">★ {{ review.rating }}</span>
            </div>
            <p class="review-content">{{ review.content }}</p>
            <span class="date-sm">{{ formatDate(review.created_at) }}</span>
          </div>
        </div>
        <p v-else class="empty-state">작성한 코멘트가 없습니다.</p>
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

const router = useRouter()
const { user, logoutUser } = useAuth()

const tabs = [
  { id: 'activity', label: '활동 기록' },
  { id: 'bookmarks', label: '내 북마크' },
  { id: 'reviews', label: '내 리뷰' }
]
const currentTab = ref('activity')

const activities = ref([])
const bookmarks = ref([])
const myReviews = ref([])

const handleLogout = async () => {
  await logoutUser()
  router.push('/')
}

const formatDate = (date) => new Date(date).toLocaleDateString()

const fetchData = async () => {
  try {
    // Parallel fetch for efficiency
    const [actData, bookData, revData] = await Promise.all([
      authService.getActivityHistory(10),
      paperService.getBookmarkedPapers(),
      authService.getMyReviews()
    ])
    activities.value = actData
    bookmarks.value = bookData
    myReviews.value = revData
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
  padding: 2rem;
  max-width: 800px;
  margin: 0 auto;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  margin-top: 2rem;
  margin-bottom: 2rem;
  padding: 2rem;
  background: #f8f9fa;
  border-radius: 12px;
}

.profile-img {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  object-fit: cover;
}

.info-text {
  flex: 1;
}

.info-text h2 {
  margin: 0 0 0.5rem 0;
  font-size: 1.5rem;
}

.info-text p {
  margin: 0;
  color: #6c757d;
}

.logout-btn {
  padding: 0.6rem 1.2rem;
  background: white;
  border: 1px solid #dc3545;
  color: #dc3545;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.2s;
}

.logout-btn:hover {
  background: #dc3545;
  color: white;
}

/* Tabs */
.tabs-nav {
  display: flex;
  gap: 1rem;
  border-bottom: 2px solid #e9ecef;
  margin-bottom: 2rem;
}

.tab-btn {
  background: none;
  border: none;
  padding: 1rem 0.5rem;
  font-size: 1.1rem;
  color: #868e96;
  cursor: pointer;
  font-weight: 600;
  position: relative;
}

.tab-btn.active {
  color: #212529;
}

.tab-btn.active::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 100%;
  height: 2px;
  background: #42b883;
}

/* Lists */
.list-item, .paper-card, .review-card {
  background: white;
  border: 1px solid #e9ecef;
  padding: 1.2rem;
  border-radius: 8px;
  margin-bottom: 1rem;
  cursor: pointer;
  transition: transform 0.2s;
}

.list-item:hover, .paper-card:hover, .review-card:hover {
  transform: translateY(-2px);
  border-color: #adb5bd;
}

.empty-state {
  text-align: center;
  color: #adb5bd;
  padding: 3rem;
  background: #f8f9fa;
  border-radius: 8px;
}

/* Paper Card Styles */
.paper-card h3 {
  margin: 0 0 0.5rem 0;
  font-size: 1.2rem;
}

.paper-authors {
  color: #6c757d;
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
}

.paper-tags {
  display: flex;
  gap: 0.5rem;
  font-size: 0.8rem;
  color: #868e96;
}

.tag {
  background: #e6f4ea;
  color: #1e7e34;
  padding: 0.1rem 0.4rem;
  border-radius: 4px;
}

/* Review Card Styles */
.review-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.paper-title-sm {
  font-weight: 600;
  color: #228be6;
}

.rating {
  color: #f08c00;
  font-weight: 600;
}

.review-content {
  margin: 0 0 0.5rem 0;
  color: #495057;
  line-height: 1.5;
}

.date-sm {
  font-size: 0.8rem;
  color: #adb5bd;
}

/* Activity Styles */
.item-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 0.5rem;
}

.type-badge {
  background: #e7f5ff;
  color: #1c7ed6;
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  font-size: 0.85rem;
  font-weight: 600;
}
</style>
