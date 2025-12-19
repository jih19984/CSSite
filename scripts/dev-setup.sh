#!/bin/bash

# 개발 환경 초기 설정 스크립트

set -e

echo "CS Site 개발 환경 설정 시작..."

# 1. .env 파일 확인
if [ ! -f .env ]; then
    echo "[INFO] .env 파일 생성 중..."
    cp .env.example .env
    echo "[WARNING] .env 파일이 생성되었습니다. 필요한 값들을 설정해주세요:"
    echo "   - GOOGLE_CLIENT_ID"
    echo "   - GOOGLE_CLIENT_SECRET"
    echo "   - OPENAI_API_KEY"
    echo "   - JWT_SECRET_KEY"
    echo ""
    read -p "계속하시겠습니까? (y/N): " confirm
    if [ "$confirm" != "y" ] && [ "$confirm" != "Y" ]; then
        exit 0
    fi
fi

# 2. Docker 컨테이너 빌드 및 실행
echo "[BUILD] Docker 컨테이너 빌드 중..."
docker-compose build

echo "[START] Docker 컨테이너 시작 중..."
docker-compose up -d

# 3. 데이터베이스 마이그레이션 대기
echo "[WAIT] 데이터베이스 준비 대기 중..."
sleep 5

# 4. 마이그레이션 실행 (entrypoint에서 자동 실행되지만 확인차)
echo "[MIGRATE] 데이터베이스 마이그레이션 확인 중..."
docker-compose exec backend python manage.py migrate

# 5. 슈퍼유저 생성 안내
echo ""
echo "[SUCCESS] 개발 환경 설정이 완료되었습니다!"
echo ""
echo "[NEXT STEPS] 다음 단계:"
echo "   1. 슈퍼유저 생성: docker-compose exec backend python manage.py createsuperuser"
echo "   2. 백엔드 접속: http://localhost:8000"
echo "   3. API 문서: http://localhost:8000/swagger/"
echo "   4. Admin 페이지: http://localhost:8000/admin/"
echo ""
echo "[COMMANDS] 유용한 명령어:"
echo "   - 로그 확인: docker-compose logs -f backend"
echo "   - 컨테이너 재시작: docker-compose restart backend"
echo "   - 컨테이너 종료: docker-compose down"
echo "   - Django shell: docker-compose exec backend python manage.py shell"
echo ""
