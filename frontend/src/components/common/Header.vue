<template>
  <header class="header">
    <div class="header-container">
      <!-- Logo -->
      <router-link to="/home" class="logo">
        <span class="logo-icon">📚</span>
        <span class="logo-text">CSSite</span>
      </router-link>

      <!-- Navigation -->
      <nav class="nav">
        <router-link to="/home" class="nav-link">
          <span class="nav-icon">🏠</span>
          논문 탐색
        </router-link>
        <button @click="openRecommendModal" class="nav-link nav-button">
          <span class="nav-icon">🎯</span>
          추천 받기
        </button>
      </nav>

      <!-- User Section -->
      <div class="user-section">
        <button class="login-button">
          <span class="login-icon">👤</span>
          로그인
        </button>
      </div>
    </div>
  </header>
</template>

<script setup>
import { inject } from 'vue'

const emit = defineEmits(['open-recommend'])

const openRecommendModal = () => {
  emit('open-recommend')
}
</script>

<style scoped>
.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  position: sticky;
  top: 0;
  z-index: 1000;
}

.header-container {
  max-width: 1400px;
  margin: 0 auto;
  padding: 1rem 2rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

/* Logo */
.logo {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  text-decoration: none;
  font-size: 1.8rem;
  font-weight: 800;
  color: white;
  transition: transform 0.3s;
}

.logo:hover {
  transform: scale(1.05);
}

.logo-icon {
  font-size: 2rem;
}

.logo-text {
  letter-spacing: -1px;
}

/* Navigation */
.nav {
  display: flex;
  gap: 1.5rem;
  align-items: center;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  color: white;
  text-decoration: none;
  font-weight: 600;
  padding: 0.6rem 1.2rem;
  border-radius: 25px;
  transition: all 0.3s;
  background: transparent;
  border: 2px solid transparent;
}

.nav-button {
  cursor: pointer;
  font-size: 1rem;
  font-family: inherit;
}

.nav-link:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.3);
  transform: translateY(-2px);
}

.nav-link.router-link-active {
  background: rgba(255, 255, 255, 0.25);
  border-color: rgba(255, 255, 255, 0.4);
}

.nav-icon {
  font-size: 1.2rem;
}

/* User Section */
.user-section {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.login-button {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  background: white;
  color: #667eea;
  border: none;
  padding: 0.7rem 1.5rem;
  border-radius: 25px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 1rem;
}

.login-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}

.login-icon {
  font-size: 1.2rem;
}

/* Responsive */
@media (max-width: 768px) {
  .header-container {
    padding: 1rem;
  }

  .logo-text {
    font-size: 1.4rem;
  }

  .nav {
    gap: 0.5rem;
  }

  .nav-link {
    padding: 0.5rem 0.8rem;
    font-size: 0.9rem;
  }

  .nav-icon {
    display: none;
  }
}
</style>
