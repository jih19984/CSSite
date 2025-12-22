# 📂 Frontend (프론트엔드)

이 폴더는 CS 논문 추천 서비스의 웹 인터페이스를 담당하는 **Vue.js 프로젝트**입니다.

---

## 🛠️ 기술 스택

- **Framework**: Vue.js 3 (Composition API)
- **Build Tool**: Vite
- **Routing**: Vue Router 4
- **HTTP Client**: Axios
- **Styling**: CSS (Scoped)

---

## 📋 프로젝트 구조

```
frontend/
├── src/
│   ├── components/      # 재사용 가능한 UI 컴포넌트 (PaperCard, Sidebar 등)
│   ├── composables/     # Vue Composables (useAuth, usePapers)
│   ├── pages/           # 라우터 페이지 (Home, Login, PaperDetail 등)
│   ├── router/          # 라우팅 설정
│   ├── services/        # API 통신 로직 (api.js, authService.js)
│   ├── App.vue          # 루트 컴포넌트
│   └── main.js          # 앱 진입점
├── public/              # 정적 파일
├── index.html           # HTML 템플릿
├── package.json         # 의존성 및 스크립트
└── vite.config.js       # Vite 설정 (Proxy 포함)
```

---

## 🚀 실행 방법

### 1. 사전 요구사항
- Node.js (v16 이상 권장)
- npm 또는 yarn

### 2. 의존성 설치
프로젝트 폴더(`frontend`)로 이동하여 필요한 패키지를 설치합니다.

```bash
cd frontend
npm install
```

### 3. 개발 서버 실행
로컬 개발 서버를 시작합니다.

```bash
npm run dev
```
- 실행 주소: `http://localhost:5173`
- API 프록시: `/api` 요청은 자동으로 백엔드(`http://localhost:8000`)로 전달됩니다.

### 4. 빌드 (배포용)
프로덕션 배포를 위한 정적 파일을 생성합니다.

```bash
npm run build
```
결과물은 `dist/` 폴더에 생성됩니다.

---

## ⚙️ 환경 설정

### API 연결 설정 (`vite.config.js`)
개발 환경에서는 CORS 문제를 피하기 위해 Vite의 프록시 기능을 사용합니다.

```javascript
// vite.config.js
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000', // 백엔드 주소
      changeOrigin: true,
    }
  }
}
```

### 환경 변수
필요한 경우 `.env` 파일을 생성하여 설정을 덮어쓸 수 있습니다.
- `VITE_API_BASE_URL`: API 기본 주소 (기본값: `/api`)

---

## 🔑 주요 기능

1. **사용자 인증**
   - 로그인/회원가입 (JWT 기반)
   - 토큰 자동 갱신 (Interceptor 구현)

2. **논문 탐색**
   - 카테고리별 논문 목록 조회
   - 무한 스크롤 (예정)

// filepath: c:\Users\SSAFY\Desktop\cssite\cssite\frontend\README.md
# 📂 Frontend (프론트엔드)

이 폴더는 CS 논문 추천 서비스의 웹 인터페이스를 담당하는 **Vue.js 프로젝트**입니다.

---

## 🛠️ 기술 스택

- **Framework**: Vue.js 3 (Composition API)
- **Build Tool**: Vite
- **Routing**: Vue Router 4
- **HTTP Client**: Axios
- **Styling**: CSS (Scoped)

---

## 📋 프로젝트 구조

```
frontend/
├── src/
│   ├── components/      # 재사용 가능한 UI 컴포넌트 (PaperCard, Sidebar 등)
│   ├── composables/     # Vue Composables (useAuth, usePapers)
│   ├── pages/           # 라우터 페이지 (Home, Login, PaperDetail 등)
│   ├── router/          # 라우팅 설정
│   ├── services/        # API 통신 로직 (api.js, authService.js)
│   ├── App.vue          # 루트 컴포넌트
│   └── main.js          # 앱 진입점
├── public/              # 정적 파일
├── index.html           # HTML 템플릿
├── package.json         # 의존성 및 스크립트
└── vite.config.js       # Vite 설정 (Proxy 포함)
```

---

## 🚀 실행 방법

### 1. 사전 요구사항
- Node.js (v16 이상 권장)
- npm 또는 yarn

### 2. 의존성 설치
프로젝트 폴더(`frontend`)로 이동하여 필요한 패키지를 설치합니다.

```bash
cd frontend
npm install
```

### 3. 개발 서버 실행
로컬 개발 서버를 시작합니다.

```bash
npm run dev
```
- 실행 주소: `http://localhost:5173`
- API 프록시: `/api` 요청은 자동으로 백엔드(`http://localhost:8000`)로 전달됩니다.

### 4. 빌드 (배포용)
프로덕션 배포를 위한 정적 파일을 생성합니다.

```bash
npm run build
```
결과물은 `dist/` 폴더에 생성됩니다.

---

## ⚙️ 환경 설정

### API 연결 설정 (`vite.config.js`)
개발 환경에서는 CORS 문제를 피하기 위해 Vite의 프록시 기능을 사용합니다.

```javascript
// vite.config.js
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000', // 백엔드 주소
      changeOrigin: true,
    }
  }
}
```

### 환경 변수
필요한 경우 `.env` 파일을 생성하여 설정을 덮어쓸 수 있습니다.
- `VITE_API_BASE_URL`: API 기본 주소 (기본값: `/api`)

---

## 🔑 주요 기능

1. **사용자 인증**
   - 로그인/회원가입 (JWT 기반)
   - 토큰 자동 갱신 (Interceptor 구현)

2. **논문 탐색**
   - 카테고리별 논문 목록 조회
   - 무한 스크롤 (예정)
