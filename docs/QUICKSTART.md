# ⚡ Quick Start - Docker 배포

가장 빠르게 프로덕션 환경을 시작하는 방법입니다.

## 🚀 5분 안에 배포하기

### 1. 환경 변수 설정

```bash
# .env 파일 생성
cp .env.example .env

# .env 파일 편집 (필수!)
nano .env
```

**최소한 이것들은 꼭 변경하세요:**
```env
SECRET_KEY=<랜덤 50자 문자열>
DB_PASSWORD=<강력한 비밀번호>
JWT_SECRET_KEY=<랜덤 32자 문자열>
GMS_KEY=<SSAFY GMS 키>
```

**SECRET_KEY 생성:**
```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

### 2. Docker 빌드 및 실행

```bash
# 프로덕션 환경 시작
docker compose -f docker-compose.prod.yml up -d --build
```

### 3. 초기 설정

```bash
# 슈퍼유저 생성 (관리자 계정)
docker exec -it cssite_backend_prod python manage.py createsuperuser
```

### 4. 접속 확인

- **Frontend**: http://localhost
- **Backend API**: http://localhost/api/
- **Admin Panel**: http://localhost/api/admin/

---

## 🌐 실제 서버에 배포하기

### DigitalOcean 예시

#### 1. Droplet 생성
- OS: Ubuntu 22.04
- Plan: $6/월 (1GB RAM)
- Region: Singapore

#### 2. 서버 접속 및 설정

```bash
# SSH 접속
ssh root@your-server-ip

# Docker 설치
curl -fsSL https://get.docker.com | sh

# 프로젝트 클론
git clone <your-repo-url> /var/www/cssite
cd /var/www/cssite
```

#### 3. 환경 변수 설정

```bash
cp .env.example .env
nano .env
```

**프로덕션용 필수 변경사항:**
```env
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
CORS_ALLOWED_ORIGINS=https://your-domain.com
GOOGLE_REDIRECT_URI=https://your-domain.com/api/auth/google/callback/
```

#### 4. 배포 실행

```bash
# 자동 배포 스크립트 사용
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

또는 수동으로:

```bash
docker compose -f docker-compose.prod.yml up -d --build
docker exec -it cssite_backend_prod python manage.py createsuperuser
```

---

## 🔒 HTTPS 설정 (Let's Encrypt)

### 도메인이 있는 경우

```bash
# SSL 인증서 발급
chmod +x scripts/init-ssl.sh
./scripts/init-ssl.sh your-domain.com your-email@example.com

# HTTPS 버전으로 재시작
docker compose -f docker-compose.prod.ssl.yml up -d
```

---

## 🛠️ 유용한 명령어

```bash
# 로그 보기
docker compose -f docker-compose.prod.yml logs -f

# 재시작
docker compose -f docker-compose.prod.yml restart

# 중지
docker compose -f docker-compose.prod.yml down

# DB 백업
docker exec cssite_postgres_prod pg_dump -U postgres cssite > backup.sql

# 헬스 체크
./scripts/health-check.sh
```

---

## 🐛 문제 해결

### "502 Bad Gateway" 에러
```bash
docker compose -f docker-compose.prod.yml logs backend
docker compose -f docker-compose.prod.yml restart backend
```

### CORS 에러
`.env`의 `CORS_ALLOWED_ORIGINS`에 프론트엔드 도메인이 **정확히** 포함되어 있는지 확인하세요.

### Database 연결 실패
```bash
docker exec -it cssite_postgres_prod psql -U postgres -d cssite -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

---

## 📚 더 자세한 정보

전체 배포 가이드는 [DEPLOYMENT.md](DEPLOYMENT.md)를 참고하세요.

- 배포 플랫폼별 상세 가이드
- 트러블슈팅
- 최적화 팁
- 보안 체크리스트
