<template>
  <div class="login-container">
    <!-- Optional: Add a simple decorative element to mirror Landing page feel -->
    <div class="bg-blur"></div>
    
    <div class="login-box" data-aos="fade-up">
      <h2 class="gradient-text">로그인</h2>
      <p class="login-subtitle">다시 오신 것을 환영합니다</p>
      
      <form @submit.prevent="handleLogin">
        <div class="form-group">
          <label>이메일</label>
          <input v-model="email" type="email" required placeholder="example@email.com" />
        </div>
        <div class="form-group">
          <label>비밀번호</label>
          <input v-model="password" type="password" required placeholder="••••••••" />
        </div>
        
        <div v-if="error" class="error-msg">{{ error }}</div>
        
        <button type="submit" class="submit-btn" :disabled="isLoading">
          {{ isLoading ? '로그인 중...' : '이메일로 로그인' }}
        </button>
      </form>

      <div class="divider">
        <span>또는</span>
      </div>

      <!-- Google Login Button (HTML API) -->
      <div id="g_id_onload"
           :data-client_id="googleClientId"
           data-callback="handleGoogleCallback"
           data-auto_prompt="false">
      </div>
      <div class="google-btn-container">
        <div class="g_id_signin"
             data-type="standard"
             data-size="large"
             data-theme="outline"
             data-text="sign_in_with"
             data-shape="rectangular"
             data-logo_alignment="left"
             data-width="100%">
        </div>
      </div>
      
      <div class="links">
          <p>계정이 없으신가요? <router-link to="/register" class="link-highlight">회원가입</router-link></p>
          <router-link to="/" class="back-home">홈으로 돌아가기</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import AOS from 'aos'
import 'aos/dist/aos.css'

const router = useRouter()
const { loginUser, googleLogin, isLoading, error } = useAuth()

const email = ref('')
const password = ref('')
const googleClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID

onMounted(() => {
    AOS.init({ duration: 800 })
})

const handleLogin = async () => {
  if (email.value.includes('@gmail.com')) {
    alert('Gmail 사용자는 구글 로그인을 이용해주세요.')
    router.push('/')
    return
  }

  try {
    await loginUser({ email: email.value, password: password.value })
    router.push('/home')
  } catch (err) { }
}

window.handleGoogleCallback = async (response) => {
  try {
    await googleLogin(response.credential)
    router.push('/home')
  } catch (err) {
    console.error('Google login error:', err)
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f2f5;
  font-family: 'Outfit', sans-serif;
  position: relative;
  overflow: hidden;
}

/* Decorative background blur like Landing */
.bg-blur {
    position: absolute;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(58, 123, 213, 0.1) 0%, rgba(255,255,255,0) 70%);
    top: -100px;
    right: -100px;
    z-index: 0;
}

.login-box {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  padding: 3.5rem 2.5rem;
  border-radius: 24px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.08);
  width: 100%;
  max-width: 420px;
  z-index: 1;
  text-align: center;
}

.gradient-text {
    background: linear-gradient(45deg, #2c3e50, #3a7bd5);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    font-weight: 800;
    font-size: 2.5rem;
    margin-bottom: 0.5rem;
}

.login-subtitle {
    color: #868e96;
    margin-bottom: 2.5rem;
    font-weight: 400;
}

.form-group {
  margin-bottom: 1.5rem;
  text-align: left;
}

label {
  display: block;
  margin-bottom: 0.6rem;
  font-weight: 600;
  color: #495057;
  font-size: 0.9rem;
  padding-left: 4px;
}

input {
  width: 100%;
  padding: 1rem 1.2rem;
  border: 1px solid #e9ecef;
  border-radius: 12px;
  font-size: 1rem;
  background: white;
  transition: all 0.3s ease;
}

input:focus {
  outline: none;
  border-color: #3a7bd5;
  box-shadow: 0 0 0 4px rgba(58, 123, 213, 0.1);
}

.submit-btn {
  width: 100%;
  padding: 1.1rem;
  background: linear-gradient(45deg, #2c3e50, #3a7bd5);
  color: white;
  border: none;
  border-radius: 12px;
  font-weight: 700;
  cursor: pointer;
  font-size: 1.1rem;
  margin-top: 1rem;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(44, 62, 80, 0.2);
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(44, 62, 80, 0.3);
  filter: brightness(1.1);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.divider {
  display: flex;
  align-items: center;
  text-align: center;
  margin: 2rem 0;
  color: #adb5bd;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid #e9ecef;
}

.divider span {
  padding: 0 15px;
  font-size: 0.9rem;
  font-weight: 600;
}

.google-btn-container {
    width: 100%;
    overflow: hidden;
    border-radius: 12px;
    margin-bottom: 2rem;
}

.error-msg {
  color: #fa5252;
  font-size: 0.9rem;
  margin-bottom: 1.5rem;
  background: #fff5f5;
  padding: 0.8rem;
  border-radius: 8px;
  border-left: 4px solid #fa5252;
}

.links {
  margin-top: 2rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
  font-size: 0.95rem;
  color: #495057;
}

.link-highlight {
    color: #3a7bd5;
    font-weight: 700;
    text-decoration: none;
    margin-left: 5px;
}

.link-highlight:hover {
    text-decoration: underline;
}

.back-home {
    color: #adb5bd;
    text-decoration: none;
    transition: color 0.2s;
}

.back-home:hover {
    color: #495057;
}
</style>

