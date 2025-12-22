<template>
  <div class="mypage-container">
    <h1>마이페이지</h1>
    <div class="user-info" v-if="user">
      <img :src="user.picture || 'https://via.placeholder.com/80'" alt="Profile" class="profile-img">
      <div class="info-text">
        <h2>{{ user.name || '사용자' }}</h2>
        <p>{{ user.email }}</p>
      </div>
    </div>
    <div v-else class="loading">
      <p>사용자 정보를 불러오는 중...</p>
    </div>
    
    <button @click="handleLogout" class="logout-btn">로그아웃</button>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import * as authService from '@/services/authService'

const router = useRouter()
const { user, logoutUser } = useAuth()

const handleLogout = async () => {
  await logoutUser()
  router.push('/')
}

onMounted(async () => {
  if (!user.value) {
    try {
      const userData = await authService.getMe()
      user.value = userData
    } catch (e) {
      // router.push('/login')
    }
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

.info-text h2 {
  margin: 0 0 0.5rem 0;
  font-size: 1.5rem;
}

.info-text p {
  margin: 0;
  color: #6c757d;
}

.logout-btn {
  margin-top: 2rem;
  padding: 0.8rem 1.5rem;
  background: #dc3545;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
}
</style>
