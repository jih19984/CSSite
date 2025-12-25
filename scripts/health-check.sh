#!/bin/bash

# 헬스 체크 스크립트 (cron job으로 사용 가능)
# Usage: ./scripts/health-check.sh

# 색상
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "🏥 Running health checks..."

# 컨테이너 상태 체크
echo ""
echo "📦 Container Status:"
docker-compose -f docker-compose.prod.yml ps

# Database 체크
echo ""
echo "🗄️  Database:"
if docker exec cssite_postgres_prod pg_isready -U postgres > /dev/null 2>&1; then
    echo -e "${GREEN}✅ PostgreSQL is running${NC}"
else
    echo -e "${RED}❌ PostgreSQL is down${NC}"
    exit 1
fi

# Backend 체크
echo ""
echo "⚙️  Backend:"
BACKEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/api/)
if [ "$BACKEND_STATUS" -eq 200 ] || [ "$BACKEND_STATUS" -eq 404 ]; then
    echo -e "${GREEN}✅ Backend is responding (HTTP $BACKEND_STATUS)${NC}"
else
    echo -e "${RED}❌ Backend is not responding (HTTP $BACKEND_STATUS)${NC}"
    docker-compose -f docker-compose.prod.yml logs --tail=20 backend
    exit 1
fi

# Frontend 체크
echo ""
echo "🎨 Frontend:"
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost/)
if [ "$FRONTEND_STATUS" -eq 200 ]; then
    echo -e "${GREEN}✅ Frontend is responding (HTTP $FRONTEND_STATUS)${NC}"
else
    echo -e "${RED}❌ Frontend is not responding (HTTP $FRONTEND_STATUS)${NC}"
    docker-compose -f docker-compose.prod.yml logs --tail=20 frontend
    exit 1
fi

# 디스크 사용량 체크
echo ""
echo "💾 Disk Usage:"
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 80 ]; then
    echo -e "${RED}⚠️  Disk usage is high: ${DISK_USAGE}%${NC}"
else
    echo -e "${GREEN}✅ Disk usage: ${DISK_USAGE}%${NC}"
fi

# 메모리 사용량 체크
echo ""
echo "🧠 Memory Usage:"
free -h

echo ""
echo -e "${GREEN}✅ All health checks passed!${NC}"
