<template>
  <div class="landing-container">
    <div class="content-wrapper">
      <div class="hero-section">
        <h1 class="hero-title">CSSite</h1>
        <p class="hero-subtitle">Computer Science Paper Recommendation</p>
        
        <div class="login-box">
          <!-- Google Button Container -->
          <div id="google-btn-landing" class="google-btn-wrapper"></div>
          
          <div class="divider">또는</div>
          
          <button class="email-btn" @click="router.push('/login')">
            이메일로 로그인
          </button>
          
          <button class="guest-btn" @click="router.push('/home')">
            게스트로 둘러보기
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { googleLogin } = useAuth()
ㅇ
const handleGoogleCallback = async (response) => {
  try {
    await googleLogin(response.credential)
    router.push('/home')
  } catch (err) {
    console.error('Google login error:', err)
    alert('Google 로그인에 실패했습니다.')
  }
}

onMounted(() => {
  if (window.google) {
    window.google.accounts.id.initialize({
      client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,
      callback: handleGoogleCallback
    })
    // Login.vue와 동일하게 renderButton 사용
    window.google.accounts.id.renderButton(
      document.getElementById("google-btn-landing"),
      { theme: "outline", size: "large", width: "320" } // width는 픽셀 단위 문자열 권장
    )
  }
})
</script>

<style scoped>
.landing-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
}

.content-wrapper {
  text-align: center;
  padding: 2rem;
}

.hero-title {
  font-size: 4rem;
  font-weight: 800;
  color: #2c3e50;
  margin-bottom: 1rem;
  letter-spacing: -2px;
}

.hero-subtitle {
  font-size: 1.5rem;
  color: #6c757d;
  margin-bottom: 3rem;
}

.login-box {
  background: white;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  width: 100%;
  max-width: 380px;
  margin: 0 auto;
}

.google-btn-wrapper {
  display: flex;
  justify-content: center;
  margin-bottom: 1rem;
  min-height: 40px; /* 버튼 로딩 전 공간 확보 */
}

.divider {
  margin: 1.5rem 0;
  color: #adb5bd;
  font-size: 0.9rem;
  display: flex;
  align-items: center;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid #dee2e6;
}

.divider::before { margin-right: 10px; }
.divider::after { margin-left: 10px; }

.email-btn, .guest-btn {
  width: 100%;
  padding: 0.8rem;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 1rem;
}

.email-btn {
  background: #2c3e50;
  color: white;
  border: none;
  margin-bottom: 0.8rem;
}

.email-btn:hover {
  background: #1a252f;
}

.guest-btn {
  background: white;
  color: #6c757d;
  border: 1px solid #dee2e6;
}

.guest-btn:hover {
  background: #f8f9fa;
}
</style>
