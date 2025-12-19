import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path' // 1. path 모듈을 가져와야 합니다.

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      // 2. __dirname 대신 path.resolve를 사용하여 절대 경로를 맞춥니다.
      // process.cwd()는 현재 프로젝트의 루트 폴더를 의미합니다.
      '@': path.resolve(process.cwd(), 'src') 
    },
  },
})