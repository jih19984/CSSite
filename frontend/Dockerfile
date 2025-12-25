# Build stage
FROM node:18-alpine as build

WORKDIR /app

# 의존성 설치
COPY package.json package-lock.json ./
RUN npm ci || npm install

# 소스 코드 복사 및 빌드
COPY . .
RUN npm run build

# Production stage - Nginx로 정적 파일 서빙
FROM nginx:alpine

# 빌드된 파일 복사
COPY --from=build /app/dist /usr/share/nginx/html

# Nginx 설정 복사
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 포트 노출
EXPOSE 80

# Nginx 실행
CMD ["nginx", "-g", "daemon off;"]
