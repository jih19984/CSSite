#!/bin/bash

# 자동 배포 스크립트
# Usage: ./scripts/deploy.sh

set -e  # 에러 발생 시 중단

echo "🚀 Starting deployment..."

# 색상 정의
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 환경 변수 체크
if [ ! -f .env ]; then
    echo -e "${RED}❌ .env file not found!${NC}"
    echo "Please copy .env.example to .env and configure it."
    exit 1
fi

# Git 최신 코드 가져오기
echo -e "${YELLOW}📥 Pulling latest code from git...${NC}"
git pull origin master

# 백업 생성
echo -e "${YELLOW}💾 Creating database backup...${NC}"
BACKUP_FILE="backup_$(date +%Y%m%d_%H%M%S).sql"
docker exec cssite_postgres_prod pg_dump -U postgres cssite > "backups/$BACKUP_FILE" 2>/dev/null || {
    echo -e "${YELLOW}⚠️  No existing database to backup${NC}"
    mkdir -p backups
}

# Docker 이미지 빌드
echo -e "${YELLOW}🔨 Building Docker images...${NC}"
docker compose -f docker-compose.prod.yml build

# 컨테이너 재시작
echo -e "${YELLOW}🔄 Restarting containers...${NC}"
docker compose -f docker-compose.prod.yml up -d

# 마이그레이션 실행
echo -e "${YELLOW}📊 Running database migrations...${NC}"
docker exec cssite_backend_prod python manage.py migrate --noinput

# Static 파일 수집
echo -e "${YELLOW}📦 Collecting static files...${NC}"
docker exec cssite_backend_prod python manage.py collectstatic --noinput

# 헬스 체크
echo -e "${YELLOW}🏥 Health check...${NC}"
sleep 5

# Backend 체크
if curl -f http://localhost/api/ > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Backend is healthy${NC}"
else
    echo -e "${RED}❌ Backend health check failed${NC}"
    echo "Check logs: docker compose -f docker-compose.prod.yml logs backend"
fi

# Frontend 체크
if curl -f http://localhost/ > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Frontend is healthy${NC}"
else
    echo -e "${RED}❌ Frontend health check failed${NC}"
    echo "Check logs: docker compose -f docker-compose.prod.yml logs frontend"
fi

# 오래된 이미지 정리
echo -e "${YELLOW}🧹 Cleaning up old images...${NC}"
docker image prune -f

echo -e "${GREEN}🎉 Deployment completed successfully!${NC}"
echo ""
echo "📊 Container status:"
docker compose -f docker-compose.prod.yml ps

echo ""
echo "📝 View logs: docker compose -f docker-compose.prod.yml logs -f"
echo "🔄 Rollback: docker compose -f docker-compose.prod.yml down && git checkout <previous-commit>"
