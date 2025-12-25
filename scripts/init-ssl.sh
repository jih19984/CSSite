#!/bin/bash

# Let's Encrypt SSL 인증서 초기 설정 스크립트
# Usage: ./scripts/init-ssl.sh your-domain.com your-email@example.com

DOMAIN=$1
EMAIL=$2

if [ -z "$DOMAIN" ] || [ -z "$EMAIL" ]; then
    echo "Usage: $0 <domain> <email>"
    echo "Example: $0 myapp.com admin@myapp.com"
    exit 1
fi

echo "🔐 Starting SSL setup for $DOMAIN..."

# 필요한 디렉토리 생성
mkdir -p nginx certbot/conf certbot/www

# 임시 Nginx 설정 생성 (HTTP only, for certbot challenge)
cat > nginx/temp.conf << EOF
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 301 https://\$host\$request_uri;
    }
}
EOF

echo "📝 Creating temporary nginx config..."

# Nginx 컨테이너 시작 (임시 설정으로)
docker run -d --name temp_nginx \
    -p 80:80 \
    -v $(pwd)/nginx/temp.conf:/etc/nginx/conf.d/default.conf \
    -v $(pwd)/certbot/www:/var/www/certbot \
    nginx:alpine

echo "🚀 Starting temporary nginx..."

# Let's Encrypt 인증서 발급
echo "📜 Requesting SSL certificate from Let's Encrypt..."
docker run --rm \
    -v $(pwd)/certbot/conf:/etc/letsencrypt \
    -v $(pwd)/certbot/www:/var/www/certbot \
    certbot/certbot certonly \
    --webroot \
    --webroot-path=/var/www/certbot \
    --email $EMAIL \
    --agree-tos \
    --no-eff-email \
    -d $DOMAIN \
    -d www.$DOMAIN

# 임시 Nginx 중지
echo "🛑 Stopping temporary nginx..."
docker stop temp_nginx
docker rm temp_nginx

# 실제 Nginx 설정 생성
echo "📝 Creating production nginx config..."
cat > nginx/nginx.conf << 'EOF'
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;

    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;

    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css text/xml text/javascript
               application/x-javascript application/xml+rss
               application/json application/javascript;

    include /etc/nginx/conf.d/*.conf;
}
EOF

cat > nginx/ssl.conf << EOF
# HTTP -> HTTPS 리다이렉트
server {
    listen 80;
    server_name $DOMAIN www.$DOMAIN;

    location /.well-known/acme-challenge/ {
        root /var/www/certbot;
    }

    location / {
        return 301 https://\$host\$request_uri;
    }
}

# HTTPS 서버
server {
    listen 443 ssl http2;
    server_name $DOMAIN www.$DOMAIN;

    # SSL 설정
    ssl_certificate /etc/letsencrypt/live/$DOMAIN/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/$DOMAIN/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # 보안 헤더
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;

    # 프론트엔드 (SPA)
    root /usr/share/nginx/html;
    index index.html;

    # API 프록시
    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        proxy_read_timeout 120s;
    }

    # Django Static 파일
    location /static/ {
        alias /var/www/static/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Django Media 파일
    location /media/ {
        alias /var/www/media/;
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Vue Router (SPA fallback)
    location / {
        try_files \$uri \$uri/ /index.html;
    }

    # 정적 파일 캐싱
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }
}
EOF

echo "✅ SSL setup complete!"
echo ""
echo "🎉 Next steps:"
echo "1. Update your .env file with HTTPS URLs"
echo "2. Run: docker-compose -f docker-compose.prod.ssl.yml up -d"
echo "3. Check: https://$DOMAIN"
