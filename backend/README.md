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
├── reviews/             # 논문 리뷰
│   └── models.py
├── bookmarks/           # 북마크 관리
│   └── models.py
├── requirements.txt     # Python 패키지
├── .env.example         # 환경 변수 예시
└── manage.py
```

## 데이터베이스 모델

### User
- 이메일 기반 인증
- Google OAuth 로그인
- 프로필 정보 (name, picture)

### Paper
- 논문 메타데이터 (제목, 저자, 요약, URL, 출판일)
- 카테고리 (ForeignKey to Category)
- 토픽 (ManyToMany to Topic)
- 임베딩 벡터 (1536차원, pgvector)

### Category
- 논문 분류 카테고리 (cs.AI, cs.CV 등)

### Topic
- 논문 주제 태그 (Transformer, BERT 등)

### PaperSummary
- 난이도별 요약 (basic, intermediate, advanced)

### Review
- 논문 리뷰 (평점 1-5, 코멘트)
- 유니크 제약: 사용자당 논문 1개 리뷰

### Bookmark
- 논문 북마크
- 유니크 제약: 사용자당 논문 1개 북마크

## 설치 및 실행

### 1. 사전 요구사항

- Python 3.10+
- Docker & Docker Compose
- Git

### 2. 저장소 클론

```bash
git clone <repository-url>
cd cssite/backend
```

### 3. 가상환경 생성 및 활성화

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 4. 패키지 설치

```bash
pip install -r requirements.txt
```

### 5. 환경 변수 설정

```bash
# .env.example을 .env로 복사
cp .env.example .env

# .env 파일 편집하여 실제 값 입력
# - GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET
# - OPENAI_API_KEY
# - GMS_KEY
```

### 6. PostgreSQL + pgvector 실행

프로젝트 루트에서 Docker Compose 실행:

```bash
cd ..
docker-compose up -d
```

데이터베이스 상태 확인:

```bash
docker ps
docker logs cssite_postgres
```

### 7. 마이그레이션

```bash
cd backend
python manage.py makemigrations
python manage.py migrate
```

### 8. 슈퍼유저 생성 (선택사항)

```bash
python manage.py createsuperuser
```

### 9. 개발 서버 실행

```bash
python manage.py runserver
```

서버가 `http://127.0.0.1:8000/`에서 실행됩니다.

## API 문서

API 명세는 `/docs/api.md`를 참조하세요.

주요 엔드포인트:

- `GET /api/papers/` - 논문 목록
- `GET /api/papers/{id}/` - 논문 상세
- `POST /api/auth/google/` - Google OAuth 로그인
- `POST /api/reviews/` - 리뷰 작성
- `POST /api/bookmarks/` - 북마크 추가
- `POST /api/recommend/` - 논문 추천

## 데이터 초기화

fixtures 데이터를 데이터베이스에 로드:

```bash
# 카테고리 데이터 로드
python manage.py loaddata categories

# 논문 데이터 로드 (별도 스크립트 작성 필요)
python manage.py load_papers
```

## 개발 가이드

### 새로운 앱 추가

```bash
python manage.py startapp app_name
```

`config/settings.py`의 `INSTALLED_APPS`에 추가:

```python
INSTALLED_APPS = [
    ...
    'app_name',
]
```

### 모델 변경 시

```bash
python manage.py makemigrations
python manage.py migrate
```

### 테스트 실행

```bash
python manage.py test
```

## pgvector 사용 예시

```python
from papers.models import Paper
from pgvector.django import CosineDistance

# 유사 논문 검색
target_paper = Paper.objects.get(id=1)
similar_papers = Paper.objects.annotate(
    distance=CosineDistance('embedding', target_paper.embedding)
).order_by('distance')[:10]
```

## 환경 변수

| 변수명 | 설명 | 기본값 |
|--------|------|--------|
| SECRET_KEY | Django 시크릿 키 | - |
| DEBUG | 디버그 모드 | True |
| DB_NAME | 데이터베이스 이름 | cssite |
| DB_USER | 데이터베이스 사용자 | postgres |
| DB_PASSWORD | 데이터베이스 비밀번호 | postgres |
| DB_HOST | 데이터베이스 호스트 | localhost |
| DB_PORT | 데이터베이스 포트 | 5432 |
| GOOGLE_CLIENT_ID | Google OAuth 클라이언트 ID | - |
| GOOGLE_CLIENT_SECRET | Google OAuth 클라이언트 시크릿 | - |
| OPENAI_API_KEY | OpenAI API 키 | - |
| GMS_KEY | SSAFY GMS 키 | - |

## 문제 해결

### PostgreSQL 연결 오류

```bash
# Docker 컨테이너 재시작
docker-compose down
docker-compose up -d

# 로그 확인
docker logs cssite_postgres
```

### pgvector 확장 오류

```bash
# PostgreSQL 컨테이너에 접속
docker exec -it cssite_postgres psql -U postgres -d cssite

# 확장 확인
\dx

# 수동 설치 (필요 시)
CREATE EXTENSION IF NOT EXISTS vector;
```

### 마이그레이션 오류

```bash
# 모든 마이그레이션 초기화
python manage.py migrate --fake-initial

# 특정 앱만 초기화
python manage.py migrate papers --fake-initial
```

## 브랜치 전략

- `main`: 프로덕션 배포
- `develop`: 개발 통합
- `backend/feature/*`: 백엔드 기능 개발
- `backend/fix/*`: 백엔드 버그 수정

자세한 내용은 `/docs/BRANCH_STRATEGY.md` 참조

## 라이선스

MIT License
