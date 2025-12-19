import { createRouter, createWebHistory } from 'vue-router'

import Landing from '@/pages/Landing.vue'
import Home from '@/pages/Home.vue'
import PaperDetail from '@/pages/PaperDetail.vue'

const routes = [
  { 
    path: '/', 
    name: 'Landing',
    component: Landing 
  },
  { 
    path: '/home', 
    name: 'Home',
    component: Home 
  },
  { 
    path: '/paper/:id', 
    name: 'PaperDetail',
    component: PaperDetail 
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
