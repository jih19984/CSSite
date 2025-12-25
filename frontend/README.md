# 📂 CSSite Frontend (프론트엔드)

이 폴더는 **컴퓨터 공학 논문 추천 서비스 (CSSite)**의 웹 인터페이스를 담당하는 Vue.js 프로젝트입니다. 최신 웹 기술을 활용하여 사용자에게 인터랙티브하고 직관적인 논문 탐색 경험을 제공합니다.

---

## 🛠️ 기술 스택 (Tech Stack)

- **Framework**: [Vue.js 3](https://vuejs.org/) (Composition API)
- **Build Tool**: [Vite](https://vitejs.dev/)
- **Visuals & Animation**:
  - [Three.js](https://threejs.org/): 3D 파티클 시스템 및 모핑 애니메이션
  - [GSAP](https://greensock.com/gsap/): 스크롤 기반 타임라인 애니메이션 (ScrollTrigger)
  - [AOS (Animate On Scroll)](https://michalsnik.github.io/aos/): 요소 스크롤 등장 효과
- **Routing**: [Vue Router 4](https://router.vuejs.org/)
- **HTTP Client**: [Axios](https://axios-http.com/) (Interceptor를 통한 자동 토큰 갱신)
- **Styling**: Vanilla CSS (Scoped)

---

## 📋 프로젝트 구조 (Project Structure)

```text
frontend/
├── src/
│   ├── components/      # 공통 UI 컴포넌트
│   │   ├── PaperCard.vue    # 메인/검색 결과의 논문 카드 요소
│   │   └── Sidebar.vue      # 카테고리 필터 및 내비게이션 사이드바
│   ├── pages/           # 라우트 페이지 컴포넌트
│   │   ├── Landing.vue      # 3D 애니메이션 기반 랜딩 페이지
│   │   ├── Home.vue         # 최신 논문 서치 및 피드
│   │   ├── PaperDetail.vue  # 논문 상세 정보 및 AI 요약
│   │   ├── PaperRecommendation.vue # 맞춤 추천 논문 목록
│   │   ├── Login.vue / Register.vue # 인증 페이지
│   │   └── MyPage.vue / HistoryDetail.vue # 사용자 정보 및 활동 기록
│   ├── services/        # API 통신 모듈
│   │   ├── api.js           # 기본 Axios 인스턴스 설정 (Interceptor 포함)
│   │   ├── authService.js   # 로그인, 로그아웃, 소셜 인증 관련
│   │   └── paperService.js  # 논문 조회, 검색, 북마크 관련 등
│   ├── composables/     # 전역 상태 및 로직 공유 (Composition API)
│   │   ├── useAuth.js       # 유저 상태 및 인증 로직
│   │   └── usePapers.js     # 논문 데이터 처리 로직
│   ├── router/          # Vue Router 설정 및 가드 (requiresAuth 등)
│   ├── App.vue          # 메인 레이아웃 및 알림 관리
│   └── main.js          # 라이브러리 초기화 및 앱 시작점
├── package.json         # 프로젝트 의존성 및 스크립트 정의
└── vite.config.js       # 개발 서버 프록시 및 빌드 최적화 설정
```

---

## ✨ 핵심 기능 (Key Features)

### 1. 3D 스토리텔링 랜딩 페이지
- **Interactive 3D Particles**: Three.js를 활용하여 사용자가 스크롤함에 따라 파티클이 **신경망 → 정사면체 → 정육면체 → 구 → 폭발** 순으로 모핑되는 고난도 애니메이션을 구현했습니다.
- **Typewriter Effect**: 텍스트가 한 글자씩 출력되는 효과로 서비스의 성격을 강조합니다.

### 2. 전문적인 논문 탐색 및 필터링
- **AI 기반 추천 시스템 연동**: 백엔드 AI 모델과 연동하여 사용자의 관심사에 맞는 논문을 실시간으로 추천받습니다.
- **난이도별 요약 기능**: 논문 상세 페이지에서 자신의 수준(Basic, Intermediate, Advanced)에 맞는 AI 요약을 확인할 수 있습니다.

### 3. 고도화된 인증 시스템
- **Google OAuth**: 구글 계정을 통한 간편 로그인 지원.
- **JWT 자동 갱신**: Access Token 만료 시 Interceptor를 통해 Refresh Token으로 자동 갱신(Silent Refresh)하여 끊김 없는 사용자 경험을 제공합니다.

---

## 🚀 실행 가이드 (Setup & Running)

### 1. 의존성 설치
```bash
cd frontend
npm install
```

### 2. 개발 서버 실행
```bash
npm run dev
```
- 기본 주소: `http://localhost:5173`
- 백엔드 연동: `vite.config.js`의 프록시 설정에 의해 `/api` 요청은 자동으로 로컬 백엔드(`:8000`)로 연결됩니다.

### 3. 프로덕션 빌드
```bash
npm run build
```
결과물은 `dist/` 폴더에 생성되며 정적 웹 서버에 배포 가능합니다.

---

## ⚙️ 환경 변수 설정
파일: `.env`
- `VITE_GOOGLE_CLIENT_ID`: 구글 클라우드 콘솔에서 발급받은 클라이언트 ID
- `VITE_API_BASE_URL`: API 서버 주소 (배포 시 필요)
