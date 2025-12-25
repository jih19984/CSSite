#!/bin/bash

# 자체 서명 SSL 인증서 생성 스크립트
# Let's Encrypt Rate Limit 회피용 임시 솔루션

DOMAIN=$1

if [ -z "$DOMAIN" ]; then
    echo "Usage: $0 <domain>"
    echo "Example: $0 cssite.kro.kr"
    exit 1
fi

echo "🔐 Creating self-signed SSL certificate for $DOMAIN..."

# 필요한 디렉토리 생성
mkdir -p certbot/conf/live/$DOMAIN

# 자체 서명 인증서 생성 (10년 유효)
openssl req -x509 -nodes -days 3650 \
    -newkey rsa:2048 \
    -keyout certbot/conf/live/$DOMAIN/privkey.pem \
    -out certbot/conf/live/$DOMAIN/fullchain.pem \
    -subj "/C=KR/ST=Seoul/L=Seoul/O=CSsite/CN=$DOMAIN" \
    -addext "subjectAltName=DNS:$DOMAIN,DNS:www.$DOMAIN"

# 권한 설정
chmod 644 certbot/conf/live/$DOMAIN/fullchain.pem
chmod 600 certbot/conf/live/$DOMAIN/privkey.pem

echo "✅ Self-signed certificate created!"
echo ""
echo "⚠️  WARNING: This is a self-signed certificate."
echo "   Browsers will show a security warning."
echo "   This is a temporary solution until Let's Encrypt rate limit resets."
echo ""
echo "Rate limit will reset at: 2025-12-25 08:13:20 UTC"
echo ""
echo "🎉 Next steps:"
echo "1. Update nginx/ssl.conf if needed"
echo "2. Run: docker compose -f docker-compose.prod.ssl.yml up -d"
echo "3. Check: https://$DOMAIN (Accept the browser warning)"
