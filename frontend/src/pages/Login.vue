<template>
  <div class="login-page">
    <div class="container">
      <div class="login-card sketch-box">
        <h1 class="sketch-underline">LOGIN</h1>
        
        <div class="image-placeholder"></div>
        
        <form @submit.prevent="handleLogin">
          <div class="form-group">
            <label>Email</label>
            <input v-model="email" type="email" class="sketch-input" placeholder="Enter your email..." required />
          </div>
          <div class="form-group">
            <label>Password</label>
            <input v-model="password" type="password" class="sketch-input" placeholder="Enter your password..." required />
          </div>
          <button type="submit" class="sketch-btn primary" :disabled="isLoading">
            {{ isLoading ? '로그인 중...' : 'SUBMIT →' }}
          </button>
        </form>
        
        <div class="divider">
          <span>OR</span>
        </div>
        
        <div id="google-signin-button"></div>
        
        <div v-if="error" class="error-message">{{ error }}</div>
        <p class="register-link">
          계정이 없으신가요? <router-link to="/register">회원가입 →</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { isLoading, error, loginUser, googleLogin } = useAuth()

const email = ref('')
const password = ref('')

const handleLogin = async () => {
  try {
    await loginUser({ email: email.value, password: password.value })
    router.push({ name: 'Home' })
  } catch (err) {
    // error는 composable에서 처리
  }
}

const handleGoogleCallback = async (response) => {
  try {
    await googleLogin(response.credential)
    router.push({ name: 'Home' })
  } catch (err) {
    console.error('Google login error:', err)
  }
}

onMounted(() => {
  // Google Sign-In 초기화
  if (window.google) {
    window.google.accounts.id.initialize({
      client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID || 'YOUR_GOOGLE_CLIENT_ID',
      callback: handleGoogleCallback
    })
    
    window.google.accounts.id.renderButton(
      document.getElementById('google-signin-button'),
      { 
        theme: 'outline', 
        size: 'large',
        width: '100%',
        text: 'continue_with',
        shape: 'pill'
      }
    )
  }
})
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fafafa;
  padding: 2rem;
}

.container {
  width: 100%;
  max-width: 450px;
}

.login-card {
  background: white;
  padding: 2.5rem;
}

.login-card h1 {
  text-align: center;
  margin-bottom: 1.5rem;
  color: var(--ink-color);
  font-size: 2.5rem;
}

.image-placeholder {
  margin-bottom: 1.5rem;
  height: 120px;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: var(--ink-color);
  font-size: 1.2rem;
}

.sketch-btn {
  width: 100%;
  margin-top: 0.5rem;
  font-size: 1.3rem;
}

.sketch-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error-message {
  margin-top: 1rem;
  padding: 1rem;
  background: #ffe5e5;
  border: 2px solid #ff4444;
  border-radius: 15px 5px 15px 5px / 5px 15px 5px 15px;
  color: #cc0000;
  text-align: center;
}

.register-link {
  text-align: center;
  margin-top: 1.5rem;
  color: var(--ink-light);
  font-size: 1.1rem;
}

.register-link a {
  color: var(--accent-color);
  font-weight: 600;
  text-decoration: underline wavy;
}

.register-link a:hover {
  color: var(--accent-hover);
}

.divider {
  text-align: center;
  margin: 1.5rem 0;
  position: relative;
}

.divider::before,
.divider::after {
  content: '';
  position: absolute;
  top: 50%;
  width: 40%;
  height: 2px;
  background: var(--ink-light);
}

.divider::before {
  left: 0;
}

.divider::after {
  right: 0;
}

.divider span {
  background: white;
  padding: 0 1rem;
  font-weight: 600;
  color: var(--ink-light);
}

#google-signin-button {
  display: flex;
  justify-content: center;
  margin-top: 0.5rem;
}

#google-signin-button > div {
  width: 100% !important;
}

.google-btn {
  width: 100%;
  background: white;
  color: var(--ink-color);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin-top: 0.5rem;
}

.google-btn:hover {
  background: #f8f9fa;
}

.google-icon {
  font-size: 1.3rem;
}
</style>
