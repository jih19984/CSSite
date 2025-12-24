<template>
  <div class="login-container">
    <div class="login-box">
      <h2>로그인</h2>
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
          {{ isLoading ? '로그인 중...' : '로그인' }}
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
      <div class="g_id_signin"
           data-type="standard"
           data-size="large"
           data-theme="outline"
           data-text="sign_in_with"
           data-shape="rectangular"
           data-logo_alignment="left"
           data-width="320">
      </div>
      
      <div class="links">
        <router-link to="/register">회원가입</router-link>
        <router-link to="/">홈으로</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { loginUser, googleLogin, isLoading, error } = useAuth()

const email = ref('')
const password = ref('')
const googleClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID

const handleLogin = async () => {
  if (email.value.includes('@gmail.com')) {
    alert('Gmail 사용자는 구글 로그인을 이용해주세요.')
    router.push('/')
    return
  }

  try {
    await loginUser({ email: email.value, password: password.value })

    router.push('/home')
  } catch (err) {
    // Error handled in composable
  }
}

// Global callback for Google Sign-In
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
.login-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
}

.login-box {
  background: white;
  padding: 2.5rem;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
  width: 100%;
  max-width: 400px;
}

h2 {
  text-align: center;
  margin-bottom: 2rem;
  color: #2c3e50;
}

.form-group {
  margin-bottom: 1.5rem;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: #495057;
}

input {
  width: 100%;
  padding: 0.8rem;
  border: 1px solid #dee2e6;
  border-radius: 8px;
  font-size: 1rem;
}

input:focus {
  outline: none;
  border-color: #42b883;
}

.submit-btn {
  width: 100%;
  padding: 1rem;
  background: #42b883;
  color: white;
  border: none;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  font-size: 1rem;
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.divider {
  display: flex;
  align-items: center;
  text-align: center;
  margin: 1.5rem 0;
  color: #adb5bd;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid #dee2e6;
}

.divider span {
  padding: 0 10px;
  font-size: 0.9rem;
}

.google-btn {
  display: flex;
  justify-content: center;
  margin-bottom: 1.5rem;
}

.error-msg {
  color: #dc3545;
  font-size: 0.9rem;
  margin-bottom: 1rem;
  text-align: center;
}

.links {
  margin-top: 1.5rem;
  display: flex;
  justify-content: space-between;
  font-size: 0.9rem;
}
</style>
