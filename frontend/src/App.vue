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
.app-container {
  display: flex;
  min-height: 100vh;
  width: 100%;
}

.main-content {
  flex: 1;
  margin-left: 12px; /* Mini Sidebar width */
  padding: 2rem;
  background-color: #ffffff;
  transition: margin-left 0.3s;
  min-height: 100vh;
}

.main-content.full-width {
  margin-left: 0;
  padding: 0;
}
</style>
