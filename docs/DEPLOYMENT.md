# 🚀 Docker 배포 가이드

## 📋 목차
1. [사전 준비](#사전-준비)
2. [로컬에서 프로덕션 테스트](#로컬에서-프로덕션-테스트)
3. [서버 배포](#서버-배포)
4. [배포 플랫폼별 가이드](#배포-플랫폼별-가이드)
5. [트러블슈팅](#트러블슈팅)

---

## 🔧 사전 준비

### 1. 필수 소프트웨어 설치
- Docker (v20.10+)
- Docker Compose (v2.0+)

### 2. 환경 변수 설정

```bash
# .env.example을 복사하여 .env 파일 생성
cp .env.example .env

# .env 파일을 열어서 실제 값으로 변경
nano .env
```

**필수 변경 항목:**
```env
SECRET_KEY=                    # 50자 이상의 랜덤 문자열
DB_PASSWORD=                   # 강력한 DB 비밀번호
JWT_SECRET_KEY=                # 32자 이상의 랜덤 문자열
GOOGLE_CLIENT_ID=              # Google OAuth 클라이언트 ID
GOOGLE_CLIENT_SECRET=          # Google OAuth 시크릿
GMS_KEY=                       # SSAFY GMS 키
ALLOWED_HOSTS=                 # 실제 도메인 (예: myapp.com,www.myapp.com)
CORS_ALLOWED_ORIGINS=          # 프론트엔드 도메인 (예: https://myapp.com)
GOOGLE_REDIRECT_URI=           # OAuth 리다이렉트 URI
```

**SECRET_KEY 생성 방법:**
```bash
# Python으로 랜덤 키 생성
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

---

## 🧪 로컬에서 프로덕션 테스트

### 1. 프로덕션 환경 빌드 및 실행

```bash
# 프로덕션 컨테이너 빌드
docker-compose -f docker-compose.prod.yml build

# 컨테이너 실행
docker-compose -f docker-compose.prod.yml up -d

# 로그 확인
docker-compose -f docker-compose.prod.yml logs -f
```

### 2. 초기 데이터 설정

```bash
# Django 슈퍼유저 생성
docker exec -it cssite_backend_prod python manage.py createsuperuser

# (선택) 테스트 데이터 로드
docker exec -it cssite_backend_prod python manage.py loaddata /fixtures/your-fixture.json
```

### 3. 접속 확인

- Frontend: http://localhost
- Backend API: http://localhost/api/
- Admin: http://localhost/api/admin/

### 4. 중지 및 정리

```bash
# 컨테이너 중지
docker-compose -f docker-compose.prod.yml down

# 볼륨까지 완전 삭제 (주의!)
docker-compose -f docker-compose.prod.yml down -v
```

---

## 🌐 서버 배포

### 방법 1: DigitalOcean Droplet (추천)

#### 1.1 Droplet 생성
```
OS: Ubuntu 22.04 LTS
Plan: Basic - $6/월 (1GB RAM, 1 vCPU)
Datacenter: Singapore (한국 유저용)
```

#### 1.2 서버 초기 설정

```bash
# SSH 접속
ssh root@your-server-ip

# 시스템 업데이트
apt update && apt upgrade -y

# Docker 설치
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# Docker Compose 설치
apt install docker-compose-plugin -y

# Git 설치
apt install git -y
```

#### 1.3 프로젝트 배포

```bash
# 프로젝트 클론
git clone https://your-repo-url.git /var/www/cssite
cd /var/www/cssite

# 환경 변수 설정
cp .env.example .env
nano .env  # 실제 값으로 변경

# 빌드 및 실행
docker-compose -f docker-compose.prod.yml up -d --build

# 초기 마이그레이션 및 슈퍼유저 생성
docker exec -it cssite_backend_prod python manage.py migrate
docker exec -it cssite_backend_prod python manage.py createsuperuser
```

#### 1.4 도메인 연결 및 HTTPS 설정

**무료 SSL 인증서 (Let's Encrypt):**

```bash
# Nginx 설정 수정 필요
# frontend/nginx.conf에 SSL 설정 추가 후 재배포
```

---

### 방법 2: Railway (무료 시작)

#### 2.1 Railway 프로젝트 생성

1. [Railway.app](https://railway.app/) 가입
2. New Project → Deploy from GitHub repo
3. 저장소 연결

#### 2.2 서비스 설정

**Database 서비스:**
```
- New → Database → PostgreSQL
- 플러그인 설치: pgvector
```

**Backend 서비스:**
```
- Root Directory: /backend
- Build Command: docker build -f Dockerfile -t backend .
- Start Command: gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
```

**Frontend 서비스:**
```
- Root Directory: /frontend
- Build Command: npm install && npm run build
- Start Command: npx serve -s dist -l $PORT
```

#### 2.3 환경 변수 추가

Railway Dashboard → Variables에서 `.env` 내용 추가

---

### 방법 3: Render

#### 3.1 render.yaml 생성

프로젝트 루트에 `render.yaml` 생성:

```yaml
services:
  - type: web
    name: cssite-backend
    env: docker
    dockerfilePath: ./backend/Dockerfile
    envVars:
      - key: SECRET_KEY
        sync: false
      - key: DB_HOST
        fromDatabase:
          name: cssite-db
          property: host

  - type: web
    name: cssite-frontend
    env: docker
    dockerfilePath: ./frontend/Dockerfile

databases:
  - name: cssite-db
    databaseName: cssite
    user: postgres
```

#### 3.2 배포

1. [Render Dashboard](https://render.com/) 접속
2. New → Blueprint
3. GitHub 저장소 연결
4. render.yaml 자동 감지 후 배포

---

## 🔍 배포 플랫폼별 가이드

| 플랫폼 | 비용 | 난이도 | 추천도 | 특징 |
|--------|------|--------|--------|------|
| **DigitalOcean** | $6/월~ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 완전한 제어, 안정적 |
| **Railway** | 무료~$5/월 | ⭐⭐ | ⭐⭐⭐⭐ | 무료 크레딧, 간편 |
| **Render** | 무료 | ⭐⭐ | ⭐⭐⭐ | 15분 sleep 있음 |
| **Fly.io** | 무료 | ⭐⭐⭐ | ⭐⭐⭐⭐ | 글로벌 배포 |

---

## 📊 시스템 요구사항

### 최소 사양
- CPU: 1 vCPU
- RAM: 1GB (권장: 2GB)
- Storage: 25GB SSD
- Network: 1TB/월 전송량

### 권장 사양 (프로덕션)
- CPU: 2 vCPU
- RAM: 2GB
- Storage: 50GB SSD
- Database: 별도 Managed PostgreSQL

---

## 🛠️ 유용한 명령어

### 컨테이너 관리
```bash
# 전체 로그 보기
docker-compose -f docker-compose.prod.yml logs -f

# 특정 서비스 로그
docker-compose -f docker-compose.prod.yml logs -f backend

# 컨테이너 재시작
docker-compose -f docker-compose.prod.yml restart

# 컨테이너 내부 접속
docker exec -it cssite_backend_prod bash
```

### Django 관리
```bash
# 마이그레이션
docker exec -it cssite_backend_prod python manage.py migrate

# Static 파일 수집
docker exec -it cssite_backend_prod python manage.py collectstatic --noinput

# Shell 접속
docker exec -it cssite_backend_prod python manage.py shell
```

### Database 관리
```bash
# PostgreSQL 접속
docker exec -it cssite_postgres_prod psql -U postgres -d cssite

# 백업
docker exec cssite_postgres_prod pg_dump -U postgres cssite > backup.sql

# 복원
cat backup.sql | docker exec -i cssite_postgres_prod psql -U postgres cssite
```

---

## ⚠️ 트러블슈팅

### 1. "502 Bad Gateway" 에러

**원인:** Backend가 준비되지 않았음

**해결:**
```bash
# Backend 로그 확인
docker-compose -f docker-compose.prod.yml logs backend

# 재시작
docker-compose -f docker-compose.prod.yml restart backend
```

### 2. CORS 에러

**원인:** `CORS_ALLOWED_ORIGINS` 설정 오류

**해결:**
```bash
# .env 파일 확인
cat .env | grep CORS

# 프론트엔드 도메인이 정확히 포함되어 있는지 확인
# 예: CORS_ALLOWED_ORIGINS=https://myapp.com (http:// 아님!)
```

### 3. Database 연결 실패

**원인:** pgvector 확장이 설치되지 않음

**해결:**
```bash
# PostgreSQL 컨테이너 접속
docker exec -it cssite_postgres_prod psql -U postgres -d cssite

# pgvector 확장 설치
CREATE EXTENSION IF NOT EXISTS vector;
\q
```

### 4. Static 파일이 로드되지 않음

**원인:** collectstatic 미실행

**해결:**
```bash
docker exec -it cssite_backend_prod python manage.py collectstatic --noinput
docker-compose -f docker-compose.prod.yml restart backend
```

### 5. 메모리 부족 (OOM)

**원인:** 서버 메모리 부족

**해결:**
```bash
# Swap 메모리 추가 (Ubuntu)
fallocate -l 2G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

---

## 🔐 보안 체크리스트

- [ ] `.env` 파일이 `.gitignore`에 포함되어 있는지 확인
- [ ] `SECRET_KEY`를 강력한 랜덤 문자열로 변경
- [ ] `DEBUG=False`로 설정
- [ ] DB 비밀번호를 기본값에서 변경
- [ ] HTTPS 설정 (Let's Encrypt)
- [ ] ALLOWED_HOSTS에 실제 도메인만 포함
- [ ] 방화벽 설정 (80, 443 포트만 오픈)
- [ ] 정기적인 백업 설정

---

## 📚 추가 리소스

- [Docker 공식 문서](https://docs.docker.com/)
- [Django Deployment Checklist](https://docs.djangoproject.com/en/5.0/howto/deployment/checklist/)
- [DigitalOcean Tutorials](https://www.digitalocean.com/community/tutorials)
- [Railway Docs](https://docs.railway.app/)

---

## 📝 업데이트 방법

### Git Pull로 업데이트
```bash
# 서버에서 최신 코드 가져오기
cd /var/www/cssite
git pull origin master

# 재빌드 및 재시작
docker-compose -f docker-compose.prod.yml up -d --build

# 마이그레이션 실행
docker exec -it cssite_backend_prod python manage.py migrate
```

### 무중단 배포 (Blue-Green)
```bash
# 새 버전 빌드
docker-compose -f docker-compose.prod.yml build

# 순차적 재시작 (downtime 최소화)
docker-compose -f docker-compose.prod.yml up -d --no-deps --build backend
docker-compose -f docker-compose.prod.yml up -d --no-deps --build frontend
```

---

## 💡 최적화 팁

1. **프론트엔드 최적화**
   - Nginx Gzip 압축 활성화 (이미 설정됨)
   - 이미지 최적화 (WebP 변환)
   - CDN 사용 고려

2. **백엔드 최적화**
   - Gunicorn workers 조정 (CPU 코어 * 2 + 1)
   - Database 인덱스 추가
   - Redis 캐싱 도입

3. **모니터링**
   - Sentry (에러 추적)
   - Google Analytics
   - Uptime monitoring (UptimeRobot)

---

문제가 발생하면 로그를 먼저 확인하세요!
```bash
docker-compose -f docker-compose.prod.yml logs -f
```
