<template>
  <div class="landing-container">
    <!-- Section 1: Hero -->
    <section class="section hero-section">
      <div class="content">
        <!-- Typewriter effect applied here -->
        <h1 class="main-title">{{ displayedTitle }}<span class="cursor">|</span></h1>
        <p class="subtitle">{{ displayedSubtitle }}</p>
        
        <div class="scroll-down">
          <span>Scroll Down</span>
          <div class="arrow">↓</div>
        </div>
      </div>
    </section>

    <!-- Section 2: Problem -->
    <section class="section problem-section">
      <div class="content" data-aos="fade-right">
        <h2 class="section-title">매일 쏟아지는 논문들...</h2>
        <p class="section-desc">
          원하는 논문을 찾는 데 얼마나 많은 시간을 쓰고 계신가요?<br>
          검색어 하나로 수백 개의 결과를 뒤지는 것은 이제 그만.
        </p>
      </div>
    </section>

    <!-- Section 3: Solution -->
    <section class="section solution-section">
      <div class="content" data-aos="fade-left">
        <h2 class="section-title">AI 기반 맞춤 추천</h2>
        <p class="section-desc">
          CSSite는 당신의 관심사를 분석하여<br>
          꼭 필요한 논문만을 추천해 드립니다.
        </p>
      </div>
    </section>

    <!-- Section 4: Features -->
    <section class="section features-section">
      <div class="features-grid">
        <div class="feature-card" data-aos="zoom-in" data-aos-delay="100">
          <div class="icon">📊</div>
          <h3>난이도별 요약</h3>
          <p>내 수준에 맞는 설명으로 빠르게 이해하세요.</p>
        </div>
        <div class="feature-card" data-aos="zoom-in" data-aos-delay="300">
          <div class="icon">🔍</div>
          <h3>스마트 검색</h3>
          <p>키워드 뿐만 아니라 문맥을 이해하는 검색.</p>
        </div>
        <div class="feature-card" data-aos="zoom-in" data-aos-delay="500">
          <div class="icon">📑</div>
          <h3>히스토리 관리</h3>
          <p>읽었던 논문과 추천 기록을 한눈에.</p>
        </div>
      </div>
    </section>

    <!-- Section 5: CTA / Login -->
    <section class="section cta-section">
      <div class="login-box" data-aos="flip-up">
        <h2>지금 바로 시작하세요</h2>
        
        <div id="google-btn-landing" class="google-btn-wrapper"></div>
        
        <div class="divider">또는</div>
        
        <button class="email-btn" @click="router.push('/login')">
          이메일로 시작하기
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuth } from '@/composables/useAuth'
import AOS from 'aos'
import 'aos/dist/aos.css'

const router = useRouter()
const { googleLogin } = useAuth()

// Typewriter State
const displayedTitle = ref('')
const displayedSubtitle = ref('')
const fullTitle = 'CSSite'
const fullSubtitle = 'Computer Science Paper Recommendation'

const typeWriter = async (text, targetRef, speed = 100) => {
  for (let i = 0; i < text.length; i++) {
    targetRef.value += text.charAt(i)
    await new Promise(resolve => setTimeout(resolve, speed))
  }
}

const startTyping = async () => {
  await typeWriter(fullTitle, displayedTitle, 150)
  await new Promise(resolve => setTimeout(resolve, 500)) // Pause between title and subtitle
  await typeWriter(fullSubtitle, displayedSubtitle, 50)
}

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
  startTyping()

  // Initialize AOS
  AOS.init({
    duration: 1000,
    once: false,
    mirror: true
  })

  // Initialize Google Button
  if (window.google) {
    // Check if element exists before rendering to avoid errors if fast navigation happens
    const btnContainer = document.getElementById("google-btn-landing")
    if (btnContainer) {
      window.google.accounts.id.initialize({
        client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,
        callback: handleGoogleCallback
      })
      window.google.accounts.id.renderButton(
        btnContainer,
        { theme: "outline", size: "large", width: "320" }
      )
    }
  }
})
</script>

<style scoped>
.landing-container {
  overflow-x: hidden;
}

.section {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
  position: relative;
}

.hero-section {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  text-align: center;
}

.problem-section {
  background: white;
}

.solution-section {
  background: #f1f3f5;
}

.features-section {
  background: white;
}

.cta-section {
  background: linear-gradient(135deg, #e9ecef 0%, #f8f9fa 100%);
}

.main-title {
  font-size: 5rem;
  font-weight: 900;
  color: #2c3e50;
  margin-bottom: 1rem;
  letter-spacing: -2px;
  min-height: 6rem; /* Preserve height to prevent layout shift */
}

.cursor {
  display: inline-block;
  margin-left: 5px;
  animation: blink 1s infinite;
  font-weight: 100;
  color: #adb5bd;
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}

.subtitle {
  font-size: 1.5rem;
  color: #868e96;
  margin-bottom: 4rem;
  min-height: 2rem; /* Preserve height */
}

.section-title {
  font-size: 3rem;
  font-weight: 800;
  color: #343a40;
  margin-bottom: 1.5rem;
}

.section-desc {
  font-size: 1.5rem;
  color: #495057;
  line-height: 1.6;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
  max-width: 1200px;
  width: 100%;
}

.feature-card {
  background: white;
  padding: 2rem;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.05);
  text-align: center;
  border: 1px solid #f1f3f5;
  transition: transform 0.3s;
}

.feature-card:hover {
  transform: translateY(-10px);
}

.icon {
  font-size: 3rem;
  margin-bottom: 1rem;
}

.login-box {
  background: white;
  padding: 3rem;
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.1);
  text-align: center;
  width: 100%;
  max-width: 400px;
}

.login-box h2 {
  margin-bottom: 2rem;
  color: #2c3e50;
}

.scroll-down {
  position: absolute;
  bottom: 0px; /* Moved lower (closer to edge) */
  left: 50%;
  transform: translateX(-50%);
  text-align: center;
  color: #adb5bd;
  animation: bounce 2s infinite;
  padding-bottom: 1rem;
}

.arrow {
  font-size: 1.5rem;
  margin-top: 0.5rem;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {transform: translateX(-50%) translateY(0);}
  40% {transform: translateX(-50%) translateY(-10px);}
  60% {transform: translateX(-50%) translateY(-5px);}
}

.google-btn-wrapper {
  display: flex;
  justify-content: center;
  margin-bottom: 1rem;
  min-height: 40px;
}

.divider {
  margin: 1.5rem 0;
  color: #adb5bd;
  display: flex;
  align-items: center;
}

.divider::before, .divider::after {
  content: '';
  flex: 1;
  border-bottom: 1px solid #dee2e6;
}

.divider::before { margin-right: 10px; }
.divider::after { margin-left: 10px; }

.email-btn {
  width: 100%;
  padding: 1rem;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  background: #2c3e50;
  color: white;
  border: none;
  font-size: 1rem;
  transition: background 0.2s;
}

.email-btn:hover {
  background: #1a252f;
}

/* Mobile Responsiveness */
@media (max-width: 768px) {
  .features-grid {
    grid-template-columns: 1fr;
  }
  
  .main-title {
    font-size: 3rem;
  }
  
  .section-title {
    font-size: 2rem;
  }
  
  .section-desc {
    font-size: 1.2rem;
  }
}
</style>
