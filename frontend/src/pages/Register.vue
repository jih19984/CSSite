<template>
  <div class="register-container">
    <div class="register-box">
      <h2>회원가입</h2>
      <form @submit.prevent="handleRegister">
        <div class="form-group">
          <label>이름</label>
          <input v-model="name" type="text" required placeholder="이름을 입력하세요" />
        </div>
        <div class="form-group">
          <label>이메일</label>
          <input v-model="email" type="email" required placeholder="example@email.com" />
        </div>
        <div class="form-group">
          <label>비밀번호</label>
          <input v-model="password" type="password" required placeholder="비밀번호를 입력하세요" />
        </div>
        <div class="form-group">
          <label>비밀번호 확인</label>
          <input v-model="passwordConfirm" type="password" required placeholder="비밀번호를 다시 입력하세요" />
        </div>
        
        <div v-if="error" class="error-msg">{{ error }}</div>
        
        <button type="submit" class="submit-btn" :disabled="isLoading">
          {{ isLoading ? '가입 중...' : '가입하기' }}
        </button>
      </form>
      
      <div class="links">
        <router-link to="/login">이미 계정이 있으신가요?</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'

const router = useRouter()
const { registerUser, isLoading, error } = useAuth()

const name = ref('')
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')

const handleRegister = async () => {
  if (email.value.includes('@gmail.com')) {
    alert('Gmail 사용자는 구글 로그인을 이용해주세요.')
    router.push('/')
    return
  }

  if (password.value !== passwordConfirm.value) {

    error.value = '비밀번호가 일치하지 않습니다.'
    return
  }
  
  try {
    await registerUser({
      name: name.value,
      email: email.value,
      password: password.value,
      password_confirm: passwordConfirm.value
    })
    alert('회원가입이 완료되었습니다.')
    router.push('/home')
  } catch (err) {
    console.error(err)
    if (err.response && err.response.data) {
      // 백엔드 에러 메시지 처리
      const data = err.response.data
      if (typeof data === 'object') {
        // 첫 번째 에러 메시지 표시
        const firstKey = Object.keys(data)[0]
        const firstError = Array.isArray(data[firstKey]) ? data[firstKey][0] : data[firstKey]
        error.value = `${firstKey}: ${firstError}`
      } else {
        error.value = '회원가입 실패'
      }
    }
    // useAuth handles setting error.value for generic errors, but we might want to override or augment it here if needed.
    // Actually useAuth sets error.value to 'Registration failed' or detail.
    // So we might not need to set it manually unless we want specific formatting.
    // But the above logic is good for detailed field errors.
  }
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8f9fa;
}

.register-box {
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
  box-sizing: border-box;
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
  transition: background 0.2s;
}

.submit-btn:hover {
  background: #3aa876;
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.error-msg {
  color: #dc3545;
  font-size: 0.9rem;
  margin-bottom: 1rem;
  text-align: center;
  padding: 0.5rem;
  background-color: #ffe6e6;
  border-radius: 4px;
}

.links {
  margin-top: 1.5rem;
  text-align: center;
  font-size: 0.9rem;
}

.links a {
  color: #42b883;
  text-decoration: none;
}

.links a:hover {
  text-decoration: underline;
}
</style>
