import { createRouter, createWebHistory } from 'vue-router'
import { isAuthenticated } from '@/services/authService'

import Landing from '@/pages/Landing.vue'
import Home from '@/pages/Home.vue'
import Login from '@/pages/Login.vue'
import Register from '@/pages/Register.vue'
import MyPage from '@/pages/MyPage.vue'
import PaperDetail from '@/pages/PaperDetail.vue'
import PaperRecommendation from '@/pages/PaperRecommendation.vue'
import VideoRecommendation from '@/pages/VideoRecommendation.vue'

const routes = [
  { 
    path: '/', 
    name: 'Landing',
    component: Landing 
  },
  { 
    path: '/home', 
    name: 'Home',
    component: Home,
    meta: { requiresAuth: true }
  },
  { 
    path: '/login', 
    name: 'Login',
    component: Login 
  },
  { 
    path: '/register', 
    name: 'Register',
    component: Register 
  },
  { 
    path: '/paper/:id', 
    name: 'PaperDetail',
    component: PaperDetail,
    meta: { requiresAuth: true }
  },
  {
    path: '/mypage',
    name: 'MyPage',
    component: MyPage,
    meta: { requiresAuth: true }
  },
  {
    path: '/recommendation',
    name: 'Recommendation',
    component: PaperRecommendation,
    meta: { requiresAuth: true }
  },
  {
    path: '/video-recommendation',
    name: 'VideoRecommendation',
    component: VideoRecommendation,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  if (to.meta.requiresAuth && !isAuthenticated()) {
    next('/login')
  } else {
    next()
  }
})

export default router
