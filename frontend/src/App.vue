<template>
  <div id="app">
    <Header v-if="showLayout" @open-recommend="isRecommendModalOpen = true" />
    <main class="main-content" :class="{ 'no-layout': !showLayout }">
      <RouterView />
    </main>
    <Footer v-if="showLayout" />
    
    <!-- Recommend Modal -->
    <RecommendModal 
      :isOpen="isRecommendModalOpen" 
      @close="isRecommendModalOpen = false" 
    />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import Header from '@/components/common/Header.vue'
import Footer from '@/components/common/Footer.vue'
import RecommendModal from '@/components/RecommendModal.vue'

const route = useRoute()
const isRecommendModalOpen = ref(false)

// Landing 페이지에서는 Header/Footer 숨기기
const showLayout = computed(() => route.path !== '/')
</script>

<style>
/* Global Reset */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Google Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue', sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  background: #f5f7fa;
  color: #2c3e50;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  padding-top: 0;
}

.main-content.no-layout {
  padding-top: 0;
}

/* Scrollbar Styling */
::-webkit-scrollbar {
  width: 10px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 5px;
}

::-webkit-scrollbar-thumb:hover {
  background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
}
</style>