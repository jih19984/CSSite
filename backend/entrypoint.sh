#!/bin/bash

# 데이터베이스가 준비될 때까지 대기
echo "Waiting for PostgreSQL..."
while ! nc -z $DB_HOST $DB_PORT; do
  sleep 0.1
done
echo "PostgreSQL started"

# 데이터베이스 마이그레이션 실행
echo "Running migrations..."
python manage.py migrate --noinput

# static 파일 수집 (production용)
if [ "$DJANGO_ENV" = "production" ]; then
  echo "Collecting static files..."
  python manage.py collectstatic --noinput
fi

# 전달된 명령어 실행
exec "$@"
