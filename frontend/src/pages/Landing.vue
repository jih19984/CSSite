<template>
  <div class="landing-container">
    <div class="book-container" :class="{ 'page-turning': isPageTurning }">
      <!-- Left Page -->
      <div class="page page-left">
        <div class="page-content">
          <div class="logo-section">
            <h1 class="logo-title">CSSite</h1>
            <div class="logo-subtitle">Computer Science Paper Recommendation</div>
          </div>
          <div class="feature-list">
            <div class="feature-item" v-for="(feature, index) in features" :key="index">
              <div class="feature-icon">{{ feature.icon }}</div>
              <div class="feature-text">{{ feature.text }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- Right Page (Login Form) -->
      <div class="page page-right" :class="{ flip: isPageTurning }">
        <div class="page-front">
          <div class="page-content">
            <h2 class="welcome-title">로그인</h2>
            <p class="welcome-text">
              CSSite에 오신 것을 환영합니다
            </p>
            
            <div class="login-form">
              <!-- Google Login Button -->
              <button class="google-login-button" @click="handleGoogleLogin">
                <svg class="google-icon" viewBox="0 0 24 24" width="20" height="20">
                  <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                  <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                  <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                  <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                </svg>
                Google로 로그인
              </button>

              <div class="divider">
                <span>또는</span>
              </div>

              <!-- Guest Mode Button -->
              <button class="guest-button" @click="startPageTurn">
                게스트로 계속하기
                <span class="arrow">→</span>
              </button>

              <p class="login-info">
                게스트 모드에서는 일부 기능이 제한됩니다
              </p>
            </div>
          </div>
        </div>
        <div class="page-back">
          <div class="page-content">
            <div class="loading-content">
              <div class="spinner"></div>
              <p>논문 데이터를 불러오는 중...</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Background Decorations -->
    <div class="background-decoration">
      <div class="floating-paper paper-1">📄</div>
      <div class="floating-paper paper-2">📊</div>
      <div class="floating-paper paper-3">🔬</div>
      <div class="floating-paper paper-4">💡</div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isPageTurning = ref(false)

const features = [
  { icon: '🔍', text: '논문 검색 및 필터링' },
  { icon: '🎯', text: 'AI 기반 맞춤 추천' },
  { icon: '📚', text: '난이도별 요약 제공' },
  { icon: '⭐', text: '북마크 & 리뷰' }
]

const handleGoogleLogin = () => {
  // TODO: Google OAuth 로그인 구현
  alert('Google 로그인 기능은 백엔드 구현 후 추가됩니다')
  // 임시로 홈으로 이동
  // window.location.href = 'http://localhost:8000/api/auth/google/'
}

const startPageTurn = () => {
  isPageTurning.value = true
  setTimeout(() => {
    router.push('/home')
  }, 1500)
}
</script>

<style scoped>
.landing-container {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
  position: relative;
  overflow: hidden;
  perspective: 2000px;
}

.book-container {
  display: flex;
  width: 900px;
  height: 600px;
  position: relative;
  transform-style: preserve-3d;
}

.page {
  width: 50%;
  height: 100%;
  background: white;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
  position: relative;
  transform-style: preserve-3d;
}

.page-left {
  border-radius: 20px 0 0 20px;
  background: linear-gradient(to right, #f8f9fa, #ffffff);
}

.page-right {
  border-radius: 0 20px 20px 0;
  transform-origin: left center;
  transition: transform 1.5s cubic-bezier(0.645, 0.045, 0.355, 1);
  position: relative;
}

.page-right.flip {
  transform: rotateY(-180deg);
}

.page-front,
.page-back {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  border-radius: 0 20px 20px 0;
}

.page-front {
  background: white;
}

.page-back {
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  transform: rotateY(180deg);
}

.page-content {
  padding: 3rem;
  height: 100%;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

/* Left Page Styles */
.logo-section {
  text-align: center;
  margin-bottom: 3rem;
}

.logo-title {
  font-size: 4rem;
  font-weight: 800;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin: 0;
  letter-spacing: -2px;
}

.logo-subtitle {
  font-size: 0.9rem;
  color: #666;
  margin-top: 0.5rem;
  letter-spacing: 1px;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: transform 0.3s, box-shadow 0.3s;
}

.feature-item:hover {
  transform: translateX(10px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.2);
}

.feature-icon {
  font-size: 2rem;
}

.feature-text {
  font-size: 1rem;
  color: #333;
  font-weight: 500;
}

/* Right Page Styles */
.welcome-title {
  font-size: 2.5rem;
  color: #667eea;
  margin-bottom: 0.5rem;
  font-weight: 700;
}

.welcome-text {
  font-size: 1rem;
  color: #666;
  line-height: 1.8;
  margin-bottom: 2rem;
}

/* Login Form */
.login-form {
  width: 100%;
  max-width: 350px;
  margin: 0 auto;
}

.google-login-button {
  width: 100%;
  background: white;
  border: 2px solid #e0e0e0;
  padding: 1rem;
  border-radius: 12px;
  font-size: 1rem;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.8rem;
  transition: all 0.3s;
  color: #333;
}

.google-login-button:hover {
  border-color: #667eea;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
}

.google-icon {
  flex-shrink: 0;
}

.divider {
  display: flex;
  align-items: center;
  text-align: center;
  margin: 1.5rem 0;
  color: #999;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid #e0e0e0;
}

.divider span {
  padding: 0 1rem;
  font-size: 0.9rem;
}

.guest-button {
  width: 100%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  padding: 1rem;
  font-size: 1rem;
  border-radius: 12px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  transition: transform 0.3s, box-shadow 0.3s;
  font-weight: 600;
}

.guest-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 25px rgba(102, 126, 234, 0.4);
}

.arrow {
  font-size: 1.2rem;
  transition: transform 0.3s;
}

.guest-button:hover .arrow {
  transform: translateX(5px);
}

.login-info {
  text-align: center;
  color: #999;
  font-size: 0.85rem;
  margin-top: 1rem;
}

/* Loading Content */
.loading-content {
  text-align: center;
  color: #667eea;
}

.spinner {
  width: 50px;
  height: 50px;
  border: 4px solid rgba(102, 126, 234, 0.2);
  border-top-color: #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 1.5rem;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Background Decorations */
.background-decoration {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 0;
}

.floating-paper {
  position: absolute;
  font-size: 3rem;
  opacity: 0.3;
  animation: float 6s ease-in-out infinite;
}

.paper-1 {
  top: 10%;
  left: 10%;
  animation-delay: 0s;
}

.paper-2 {
  top: 70%;
  left: 15%;
  animation-delay: 1.5s;
}

.paper-3 {
  top: 20%;
  right: 15%;
  animation-delay: 3s;
}

.paper-4 {
  top: 65%;
  right: 10%;
  animation-delay: 4.5s;
}

@keyframes float {
  0%, 100% {
    transform: translateY(0) rotate(0deg);
  }
  50% {
    transform: translateY(-20px) rotate(5deg);
  }
}

/* Responsive */
@media (max-width: 968px) {
  .book-container {
    width: 90%;
    height: 500px;
    flex-direction: column;
  }

  .page {
    width: 100%;
    height: 50%;
  }

  .page-left {
    border-radius: 20px 20px 0 0;
  }

  .page-right {
    border-radius: 0 0 20px 20px;
  }

  .logo-title {
    font-size: 3rem;
  }
}
</style>
