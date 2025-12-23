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

---

## 🔒 인증 흐름 (Authentication Flow)

이 프로젝트는 **Google Login**과 **JWT**를 결합하여 안전한 인증 시스템을 구현했습니다.

### 1. Google 로그인 프로세스
1. **GIS 사용**: 프론트엔드는 Google Identity Services(GIS) SDK를 사용하여 Google 로그인을 수행합니다.
2. **ID Token 발급**: 사용자가 구글 로그인을 완료하면, 구글로부터 **ID Token**을 받습니다.
3. **토큰 전달**: 프론트엔드는 이 ID Token을 백엔드 API(`/api/auth/google/`)로 전송합니다.
4. **검증 및 승인**: 백엔드는 토큰을 검증한 후, 유효하다면 자체 **Access Token**과 **Refresh Token**을 발급합니다.

### 2. JWT 토큰 관리 전략
- **Access Token**: API 요청 시 `Authorization: Bearer <token>` 헤더에 담아 전송합니다. 만료 시간이 짧습니다.
- **Refresh Token**: Access Token이 만료되었을 때 새로운 토큰을 발급받기 위해 사용합니다. 만료 시간이 깁니다.

### 3. 자동 갱신 (Silent Refresh)
`src/services/api.js`의 interceptor를 통해 토큰 갱신을 자동화했습니다.
1. API 요청이 `401 Unauthorized` 응답을 받으면 interceptor가 이를 감지합니다.
2. `localStorage`에 저장된 Refresh Token을 사용하여 백엔드에 토큰 갱신을 요청합니다.
3. 갱신에 성공하면 새로운 Access Token으로 원래의 요청을 재시도합니다.
4. 갱신에 실패하면(Refresh Token 만료 등) 사용자를 로그아웃 처리합니다.
