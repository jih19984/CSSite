<template>
  <div class="register-container">
    <div class="bg-blur"></div>
    
    <div class="register-box" data-aos="fade-up">
      <h2 class="gradient-text">회원가입</h2>
      <p class="register-subtitle">CSSite의 여정을 함께 시작하세요</p>
      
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
          {{ isLoading ? '가입 중...' : '계정 생성하기' }}
        </button>
      </form>
      
      <div class="links">
          <p>이미 계정이 있으신가요? <router-link to="/login" class="link-highlight">로그인</router-link></p>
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
const { registerUser, isLoading, error } = useAuth()

const name = ref('')
const email = ref('')
const password = ref('')
const passwordConfirm = ref('')

onMounted(() => {
    AOS.init({ duration: 800 })
})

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
      const data = err.response.data
      if (typeof data === 'object') {
        const firstKey = Object.keys(data)[0]
        const firstError = Array.isArray(data[firstKey]) ? data[firstKey][0] : data[firstKey]
        error.value = `${firstKey}: ${firstError}`
      } else {
        error.value = '회원가입 실패'
      }
    }
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

.register-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f0f2f5;
  font-family: 'Outfit', sans-serif;
  position: relative;
  overflow: hidden;
}

.bg-blur {
    position: absolute;
    width: 500px;
    height: 500px;
    background: radial-gradient(circle, rgba(58, 123, 213, 0.1) 0%, rgba(255,255,255,0) 70%);
    bottom: -150px;
    left: -150px;
    z-index: 0;
}

.register-box {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  padding: 3.5rem 2.5rem;
  border-radius: 24px;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.08);
  width: 100%;
  max-width: 440px;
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

.register-subtitle {
    color: #868e96;
    margin-bottom: 2.5rem;
}

.form-group {
  margin-bottom: 1.2rem;
  text-align: left;
}

label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 600;
  color: #495057;
  font-size: 0.9rem;
  padding-left: 4px;
}

input {
  width: 100%;
  padding: 0.9rem 1.1rem;
  border: 1px solid #e9ecef;
  border-radius: 12px;
  font-size: 1rem;
  background: white;
  transition: all 0.3s ease;
  box-sizing: border-box;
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
  margin-top: 1.5rem;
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

.error-msg {
  color: #fa5252;
  font-size: 0.85rem;
  margin-bottom: 1rem;
  background: #fff5f5;
  padding: 0.7rem;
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

