# CSSite Frontend

논문 추천 시스템의 프론트엔드 애플리케이션입니다.

## 🎨 주요 기능

### ✨ 구현된 기능
- **화려한 랜딩 페이지**: 종이 페이지를 넘기는 듯한 애니메이션 효과
- **논문 탐색**: 카드형 레이아웃으로 논문 목록 표시
- **필터링 & 정렬**: 카테고리별 필터링, 최신순/오래된순/등록순 정렬
- **검색**: 논문 제목, 저자, 키워드 검색
- **논문 상세**: 논문 정보 및 난이도별 요약 (Basic/Intermediate/Advanced)
- **추천 모달**: YouTube URL 또는 PDF 업로드로 관련 논문 추천

### 🚧 예정된 기능
- Google OAuth 로그인
- 북마크 기능
- 리뷰 작성 및 평점
- 마이페이지

## 🛠 기술 스택

- **Framework**: Vue 3 (Composition API)
- **Router**: Vue Router 4
- **HTTP Client**: Axios
- **Build Tool**: Vite
- **Styling**: CSS (Scoped Styles)

## 📦 설치 및 실행

### 1. 의존성 설치
```bash
npm install
```

### 2. 개발 서버 실행
```bash
npm run dev
```

브라우저에서 `http://localhost:5173` 접속

### 3. 프로덕션 빌드
```bash
npm run build
```

### 4. 프로덕션 미리보기
```bash
npm run preview
```

## 🌐 API 연동

백엔드 API 주소는 `.env` 파일에서 설정합니다:

```env
VITE_API_BASE_URL=http://localhost:8000/api
```

## 📁 프로젝트 구조

```
src/
├── assets/              # 정적 파일
├── components/          # 재사용 가능한 컴포넌트
│   ├── common/         # 공통 컴포넌트 (Header, Footer)
│   ├── PaperCard.vue   # 논문 카드
│   └── RecommendModal.vue  # 추천 모달
├── pages/              # 페이지 컴포넌트
│   ├── Landing.vue     # 랜딩 페이지
│   ├── Home.vue        # 논문 목록
│   └── PaperDetail.vue # 논문 상세
├── router/             # 라우터 설정
│   └── index.js
├── services/           # API 서비스 레이어
│   ├── api.js          # Axios 인스턴스
│   └── paperService.js # 논문 API 함수
├── App.vue             # 루트 컴포넌트
├── main.js             # 진입점
└── style.css           # 전역 스타일
```

## 🎨 디자인 시스템

### 색상
- **Primary**: `#667eea` → `#764ba2` (그라데이션)
- **Background**: `#f5f7fa`
- **Text**: `#2c3e50`
- **Secondary Text**: `#7f8c8d`

### 폰트
- **한글**: Pretendard
- **영문**: System Font Stack

## 📱 반응형 디자인

- 모바일, 태블릿, 데스크톱 모두 지원
- 768px 기준 미디어 쿼리 적용

## 🔧 주요 컴포넌트

### PaperCard
논문을 카드 형태로 표시하는 컴포넌트
- 카테고리 배지
- 토픽 태그 (최대 3개)
- 제목, 저자, 요약
- 발행일
- 상세보기 버튼

### RecommendModal
논문 추천을 위한 모달 컴포넌트
- YouTube URL 입력
- PDF 파일 드래그앤드롭
- 추천 결과 표시 (유사도 점수 포함)

### Header
상단 네비게이션 바
- 로고 (CSSite)
- 메뉴 (논문 탐색, 추천 받기)
- 로그인 버튼

## 🚀 개발 가이드

### 새로운 페이지 추가
1. `src/pages/` 에 Vue 파일 생성
2. `src/router/index.js` 에 라우트 추가

### API 함수 추가
1. `src/services/paperService.js` 에 함수 작성
2. `async/await` 패턴 사용
3. 에러 처리 포함

### 컴포넌트 작성
- Composition API 사용 (`<script setup>`)
- Scoped CSS 사용
- Props와 Emits 타입 정의

## 📝 라이선스

MIT License

