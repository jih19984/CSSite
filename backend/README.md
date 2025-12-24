# CS Site Backend

Django REST Framework 기반 논문 추천 시스템 백엔드 API

## 기술 스택

- **Framework**: Django 5.0, Django REST Framework 3.14
- **Database**: PostgreSQL with pgvector extension
- **Authentication**: Google OAuth 2.0, JWT
- **Vector Search**: pgvector (1536-dimensional embeddings)
- **Containerization**: Docker, Docker Compose

## 프로젝트 구조

```
backend/
├── config/              # Django 설정
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── users/               # 사용자 인증 및 관리
│   └── models.py
├── papers/              # 논문 관리
│   └── models.py        (Paper, Category, Topic, PaperSummary)
├── documents/           # PDF 문서 관리 및 요약
│   ├── models.py        (Document, DocumentSummary)
│   └── utils/           # PDF 추출, 요약 유틸리티
├── videos/              # YouTube 영상 관리
│   └── models.py
├── reviews/             # 논문 리뷰
│   └── models.py
├── bookmarks/           # 북마크 관리
│   └── models.py
├── requirements.txt     # Python 패키지
├── Dockerfile           # Docker 이미지 빌드 설정
├── .dockerignore        # Docker 빌드 제외 파일
├── entrypoint.sh        # 컨테이너 시작 스크립트
├── .env.example         # 환경 변수 예시
└── manage.py
```

## 빠른 시작 (Docker 사용)

### 1. 사전 요구사항

- Docker 및 Docker Compose 설치
- Git

### 2. 프로젝트 클론

```bash
git clone <repository-url>
cd cssite
```

### 3. 환경 변수 설정

```bash
# 루트 디렉토리에서
cp .env.example .env
```

`.env` 파일을 열어 다음 값들을 설정:
- `SECRET_KEY`: Django 시크릿 키 (프로덕션에서는 반드시 변경)
- `JWT_SECRET_KEY`: JWT 토큰 시크릿 키 (프로덕션에서는 반드시 변경)
- `GOOGLE_CLIENT_ID`: Google OAuth 클라이언트 ID (필수)
- `GOOGLE_CLIENT_SECRET`: Google OAuth 클라이언트 시크릿 (필수)
- `GMS_KEY`: SSAFY GMS 키 (OpenAI API 호출용, 필수)

**⚠️ 중요**: Google 로그인을 사용하려면 `GOOGLE_CLIENT_ID`가 반드시 설정되어야 하며,
프론트엔드의 `.env.development` 파일에도 동일한 Client ID를 `VITE_GOOGLE_CLIENT_ID`로 설정해야 합니다.

### 4. Docker 컨테이너 시작

#### Windows
```bash
scripts\dev-setup.bat
```

#### Linux/Mac
```bash
chmod +x scripts/dev-setup.sh
./scripts/dev-setup.sh
```

또는 수동으로:
```bash
# Docker 이미지 빌드
docker-compose build --no-cache

# 컨테이너 빌드 및 시작
docker-compose up -d

# 마이그레이션 (entrypoint에서 자동 실행)
docker-compose exec backend python manage.py migrate

# 슈퍼유저 생성
docker-compose exec backend python manage.py createsuperuser

# 1. 초기 데이터 로드 (논문 메타데이터)
docker-compose exec backend python load_fixtures.py

# 2. 임베딩 데이터 로드 (선택사항, 벡터 검색용)
# 먼저 위 명령어로 메타데이터를 로드한 후 실행해야 합니다.
docker-compose exec -e WITH_EMBEDDING=true backend python load_fixtures.py
```

### 5. 접속

- **백엔드 API**: http://localhost:8000
- **Swagger API 문서**: http://localhost:8000/swagger/
- **ReDoc API 문서**: http://localhost:8000/redoc/
- **Admin 페이지**: http://localhost:8000/admin/

## 개발 가이드

### Docker 명령어

```bash
# 컨테이너 시작
docker-compose up -d

# 로그 확인
docker-compose logs -f backend         # Django 서버

# 모든 서비스 로그
docker-compose logs -f

# 컨테이너 재시작
docker-compose restart backend

# 컨테이너 중지
docker-compose down

# 컨테이너 중지 및 볼륨 삭제 (데이터베이스 초기화)
docker-compose down -v

# Django shell 접속
docker-compose exec backend python manage.py shell

# 마이그레이션 생성
docker-compose exec backend python manage.py makemigrations

# 마이그레이션 적용
docker-compose exec backend python manage.py migrate

# 테스트 실행
docker-compose exec backend python manage.py test

# 초기 데이터 로드 (메타데이터)
docker-compose exec backend python load_fixtures.py

# 임베딩 데이터 추가 로드
docker-compose exec -e WITH_EMBEDDING=true backend python load_fixtures.py
```

## Hot Reload

Docker 환경에서도 코드 변경 시 자동으로 재시작됩니다.
- `./backend` 디렉토리가 컨테이너의 `/app`에 마운트되어 있습니다.
- Django의 `runserver` 명령어가 자동으로 변경사항을 감지합니다.

## 데이터베이스

### pgvector 확장

이 프로젝트는 벡터 검색을 위해 pgvector 확장을 사용합니다.
- 임베딩 차원: 1536 (OpenAI text-embedding-3-small)
- 초기화 스크립트: `init.sql`

### 마이그레이션

마이그레이션은 컨테이너 시작 시 `entrypoint.sh`에서 자동으로 실행됩니다.

## 환경 변수

모든 환경 변수는 `.env` 파일 또는 `docker-compose.yml`에서 설정됩니다.

### 필수 환경 변수

- `SECRET_KEY`: Django 시크릿 키
- `JWT_SECRET_KEY`: JWT 토큰 시크릿 키
- `DB_*`: 데이터베이스 연결 정보

### 선택 환경 변수

- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`: Google OAuth (선택)

### OpenAI API 사용

이 프로젝트는 SSAFY GMS 게이트웨이를 통해 OpenAI API를 사용합니다.
- **요약 생성**: GPT-4o-mini를 사용한 논문/영상 요약
- **임베딩**: text-embedding-3-small을 사용한 벡터 변환
- 모든 OpenAI API 호출은 `GMS_KEY`를 통해 인증됩니다

## 트러블슈팅

### 컨테이너가 시작되지 않는 경우

```bash
# 로그 확인
docker-compose logs backend

# 컨테이너 재빌드
docker-compose build --no-cache backend
docker-compose up -d
```

### 데이터베이스 연결 오류

```bash
# DB 컨테이너 상태 확인
docker-compose ps

# DB 로그 확인
docker-compose logs db

# DB 재시작
docker-compose restart db
```

### 포트 충돌

이미 8000 또는 5432 포트를 사용 중인 경우:
```bash
# docker-compose.yml에서 포트 변경
ports:
  - "8001:8000"  # 8000 -> 8001
```
