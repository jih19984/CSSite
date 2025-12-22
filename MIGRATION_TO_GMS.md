# OpenAI API 통합: GMS 마이그레이션 가이드

## 변경 개요

모든 OpenAI API 호출을 SSAFY GMS 게이트웨이를 통해 통일했습니다.

### 변경 전 (Before)
- **요약 생성**: OpenAI SDK 직접 사용 (`OPENAI_API_KEY`)
- **임베딩 생성**: GMS 게이트웨이 사용 (`GMS_KEY`)
- ❌ 두 가지 인증 방식 혼재

### 변경 후 (After)
- **요약 생성**: GMS 게이트웨이 사용 (`GMS_KEY`)
- **임베딩 생성**: GMS 게이트웨이 사용 (`GMS_KEY`)
- ✅ 단일 인증 방식으로 통일

---

## 주요 변경 사항

### 1. 새로운 공통 클라이언트 생성
**파일**: `backend/config/gms_openai_client.py`

```python
from config.gms_openai_client import get_gms_openai_client

client = get_gms_openai_client()

# Chat Completions API
response = client.chat_completion(
    messages=[...],
    model="gpt-4o-mini",
    temperature=0.7,
    max_tokens=2000
)

# Embeddings API
embedding = client.create_embedding(
    text="논문 요약 텍스트",
    model="text-embedding-3-small"
)
```

### 2. 수정된 파일 목록

#### 백엔드 유틸리티
- ✅ `backend/papers/utils/summary_generator.py` - 논문 요약 생성
- ✅ `backend/videos/utils/transcript_summary.py` - 영상 자막 요약
- ✅ `scripts/embedding_client.py` - 임베딩 생성

#### 환경 설정
- ✅ `backend/config/settings.py` - OPENAI_API_KEY 제거, GMS_KEY만 사용
- ✅ `.env.example` - 환경 변수 템플릿 업데이트
- ✅ `backend/.env.example` - 환경 변수 템플릿 업데이트
- ✅ `backend/requirements.txt` - openai 패키지 제거

#### 문서
- ✅ `backend/README.md` - 환경 설정 가이드 업데이트
- ✅ `backend/papers/utils/README.md` - API 키 설정 변경

---

## 마이그레이션 단계

### 1. 환경 변수 업데이트

기존 `.env` 파일에서:
```bash
# 제거 (더 이상 필요 없음)
OPENAI_API_KEY=sk-...

# GMS_KEY만 유지
GMS_KEY=your-gms-key-here
```

### 2. 의존성 재설치 (선택)

OpenAI SDK를 제거하려면:
```bash
docker-compose down
docker-compose build --no-cache backend
docker-compose up -d
```

또는 로컬 개발 환경:
```bash
pip uninstall openai
pip install -r requirements.txt
```

### 3. 동작 확인

#### 논문 요약 테스트
```bash
curl -X GET "http://localhost:8000/api/papers/1/summary?level=basic"
```

#### 임베딩 스크립트 테스트
```bash
cd scripts
python embed_papers_summary.py
```

---

## 아키텍처 개선 사항

### Before: 혼재된 구조
```
[논문 요약] → OpenAI SDK → api.openai.com
[영상 요약] → OpenAI SDK → api.openai.com
[임베딩] → requests → gms.ssafy.io/gmsapi/api.openai.com
```

### After: 통일된 구조
```
[논문 요약] ↘
[영상 요약] → GMSOpenAIClient → gms.ssafy.io/gmsapi/api.openai.com
[임베딩]   ↗
```

---

## 주요 장점

1. **단일 인증 관리**: `GMS_KEY` 하나로 모든 OpenAI API 접근
2. **일관된 에러 핸들링**: 공통 클라이언트에서 에러 처리 통일
3. **유지보수성 향상**: 코드 중복 제거, 단일 진실의 원천(Single Source of Truth)
4. **의존성 감소**: `openai` 패키지 제거로 의존성 단순화
5. **SSAFY 환경 최적화**: GMS 게이트웨이 통합으로 비용 관리 용이

---

## API 엔드포인트

### GMS 게이트웨이 URL
- **Chat Completions**: `https://gms.ssafy.io/gmsapi/api.openai.com/v1/chat/completions`
- **Embeddings**: `https://gms.ssafy.io/gmsapi/api.openai.com/v1/embeddings`

### 사용 모델
- **요약 생성**: `gpt-4o-mini` (비용 효율적)
- **임베딩**: `text-embedding-3-small` (1536차원)

---

## 트러블슈팅

### GMS_KEY 오류
```
ValueError: GMS_KEY is not set in settings
```
**해결**: `.env` 파일에 `GMS_KEY`가 설정되어 있는지 확인

### Import 오류
```
ImportError: cannot import name 'get_gms_openai_client'
```
**해결**: Django 설정이 올바르게 로드되었는지 확인
```python
import django
django.setup()
```

### API 호출 실패
```
Exception: OpenAI API 호출 중 오류가 발생했습니다
```
**해결**:
1. GMS_KEY 값이 유효한지 확인
2. 네트워크 연결 확인
3. 로그에서 상세 에러 메시지 확인

---

## 롤백 가이드

만약 문제가 발생하여 이전 방식으로 되돌려야 한다면:

1. Git을 사용하여 이전 커밋으로 복원:
```bash
git log  # 이전 커밋 해시 확인
git checkout <commit-hash>
```

2. 환경 변수 복원:
```bash
OPENAI_API_KEY=your-openai-api-key
```

3. 의존성 복원:
```bash
pip install openai==1.10.0
```

---

## 테스트 체크리스트

- [ ] 논문 요약 생성 (basic, intermediate, advanced)
- [ ] 영상 자막 요약 생성
- [ ] 임베딩 스크립트 실행
- [ ] Docker 컨테이너 빌드 및 실행
- [ ] API 엔드포인트 응답 확인

---

**작업 완료일**: 2025-12-22
**작업자**: Claude Code
**버전**: 1.0.0
