<template>
  <div class="register-page">
    <div class="container">
      <div class="register-card sketch-box">
        <h1 class="sketch-underline">SIGN UP</h1>
        <form @submit.prevent="handleRegister">
          <div class="form-group">
            <label>Name</label>
            <input v-model="name" type="text" class="sketch-input" placeholder="Enter your name..." required />
          </div>
          <div class="form-group">
            <label>Email</label>
            <div class="email-input-group">
              <input 
                v-model="email" 
                type="email"
                class="sketch-input" 
                placeholder="email@example.com" 
                required 
                @input="resetEmailCheck"
              />
              <button
                type="button"
                class="sketch-btn btn-check-email"
                @click="checkEmailAvailability"
                :disabled="!email || isCheckingEmail"
              >
                {{ isCheckingEmail ? '확인 중...' : '중복 확인' }}
              </button>
            </div>
            <p v-if="emailCheckMessage" :class="emailCheckStatus">
              {{ emailCheckMessage }}
            </p>
          </div>
          <div class="form-group">
            <label>Password</label>
            <input v-model="password" type="password" class="sketch-input" placeholder="8+ characters..." required />
          </div>
          <div class="form-group">
            <label>Confirm Password</label>
            <input v-model="passwordConfirm" type="password" class="sketch-input" placeholder="Re-enter password..." required />
          </div>
          <button type="submit" class="sketch-btn primary" :disabled="isLoading || !isEmailChecked">
            {{ isLoading ? '가입 중...' : 'CREATE ACCOUNT →' }}
          </button>
          <p v-if="!isEmailChecked && email" class="warning">
            ⚠️ 이메일 중복 확인을 먼저 해주세요
          </p>
        </form>
        <div v-if="error" class="error">{{ error }}</div>
        <p class="login-link">
          이미 계정이 있으신가요? <router-link to="/login">로그인</router-link>
        </p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import api from '@/services/api'

const router = useRouter()
const { isLoading, error, registerUser } = useAuth()

const name = ref('')
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')

const isCheckingEmail = ref(false)
const emailCheckMessage = ref('')
const emailCheckStatus = ref('') // 'success' or 'error'
const isEmailChecked = ref(false)

// 이메일 입력 시 체크 상태 초기화
const resetEmailCheck = () => {
  isEmailChecked.value = false
  emailCheckMessage.value = ''
  emailCheckStatus.value = ''
}

// 이메일 중복 확인
const checkEmailAvailability = async () => {
  if (!email.value) return

  isCheckingEmail.value = true
  emailCheckMessage.value = ''

  try {
    // 임시 회원가입 시도로 이메일 중복 체크
    await api.post('/auth/register/', {
      name: 'temp_check_' + Date.now(),
      email: email.value,
      password: 'TempCheck123!@#',
      password_confirm: 'TempCheck123!@#'
    })

    // 성공하면 사용 가능 (실제로는 이 케이스에 도달하지 않음)
    emailCheckMessage.value = '✓ 사용 가능한 이메일입니다'
    emailCheckStatus.value = 'success'
    isEmailChecked.value = true

  } catch (err) {
    if (err.response?.data?.email) {
      // 이메일 중복 에러
      emailCheckMessage.value = '✗ 이미 사용 중인 이메일입니다'
      emailCheckStatus.value = 'error'
      isEmailChecked.value = false
    } else {
      // 다른 에러 (name, password 등) = 이메일은 사용 가능
      emailCheckMessage.value = '✓ 사용 가능한 이메일입니다'
      emailCheckStatus.value = 'success'
      isEmailChecked.value = true
    }
  } finally {
    isCheckingEmail.value = false
  }
}

const handleRegister = async () => {
  if (!isEmailChecked.value) {
    error.value = '이메일 중복 확인을 먼저 해주세요'
    return
  }

  try {
    await registerUser({
      name: name.value,
      email: email.value,
      password: password.value,
      password_confirm: passwordConfirm.value
    })
    // 회원가입 성공 시 자동 로그인되어 홈으로 이동
    router.push({ name: 'Home' })
  } catch (err) {
    // error는 composable에서 처리
  }
}
</script>

<style scoped>
.register-page {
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

.register-card {
  background: white;
  padding: 2.5rem;
}

.register-card h1 {
  text-align: center;
  margin-bottom: 1.5rem;
  color: var(--ink-color);
  font-size: 2.5rem;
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

.email-input-group {
  display: flex;
  gap: 0.5rem;
  align-items: flex-start;
}

.email-input-group input {
  flex: 1;
}

.btn-check-email {
  padding: 12px 15px;
  white-space: nowrap;
  font-size: 0.9rem;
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

.success {
  color: #22c55e;
  font-size: 0.95rem;
  margin-top: 0.5rem;
  font-weight: 600;
}

.error {
  color: #ef4444;
  font-size: 0.95rem;
  margin-top: 0.5rem;
  font-weight: 600;
}

.warning {
  margin-top: 1rem;
  padding: 0.75rem;
  background: #fff3cd;
  border: 2px solid #ffc107;
  border-radius: 15px 5px 15px 5px / 5px 15px 5px 15px;
  color: #856404;
  text-align: center;
  font-weight: 600;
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

.login-link {
  text-align: center;
  margin-top: 1.5rem;
  color: var(--ink-light);
  font-size: 1.1rem;
}

.login-link a {
  color: var(--accent-color);
  font-weight: 600;
  text-decoration: underline wavy;
}

.login-link a:hover {
  color: var(--accent-hover);
}
</style>
