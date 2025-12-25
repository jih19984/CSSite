<template>
  <div class="app-container">
    <Sidebar v-if="showSidebar" />
    <main :class="['main-content', { 'full-width': !showSidebar }]">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import Sidebar from '@/components/Sidebar.vue'

const route = useRoute()

const showSidebar = computed(() => {
  // Hide sidebar on Landing, Login, Register pages
  const hiddenRoutes = ['Landing', 'Login', 'Register']
  return !hiddenRoutes.includes(route.name)
})
</script>

<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800;900&display=swap');

:root {
  --primary-gradient: linear-gradient(45deg, #2c3e50, #3a7bd5);
  --primary-color: #3a7bd5;
  --text-dark: #1e293b;
  --text-muted: #64748b;
  --bg-light: #f8fafc;
}

body {
  margin: 0;
  padding: 0;
  font-family: 'Outfit', sans-serif;
  color: var(--text-dark);
  background-color: var(--bg-light);
  -webkit-font-smoothing: antialiased;
}

.app-container {
  display: flex;
  min-height: 100vh;
  width: 100%;
}

.main-content {
  flex: 1;
  padding: 2.5rem;
  background-color: var(--bg-light);
  min-height: 100vh;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
}

/* Ensure child containers like .recommendation-container center themselves */
.main-content > * {
  width: 100%;
}

.main-content.full-width {
  padding: 0;
}

/* Standardized scrollbar */
::-webkit-scrollbar {
  width: 8px;
}
::-webkit-scrollbar-track {
  background: transparent;
}
::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 4px;
}
::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

/* Responsive adjustment */
@media (max-width: 1024px) {
  .main-content {
    padding: 1.5rem;
  }
}

@media (max-width: 768px) {
  .main-content {
    padding: 1rem;
  }
}
</style>
