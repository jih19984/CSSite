# 📊 Fixtures (데이터 저장소)

이 폴더에는 arXiv에서 수집한 **논문 데이터**와 **처리된 데이터**가 저장됩니다.

---

## 📁 폴더 구조

```
fixtures/
├── cleaned/              # 정제된 원본 데이터
│   ├── categories.json          # 카테고리 정보
│   └── papers_dataset.json      # 수집된 논문 데이터
│
└── embedding/            # 임베딩 처리된 데이터
    └── papers_with_embedding.json   # 임베딩 벡터가 추가된 논문 데이터
```

---

## 📄 파일 설명

### 1. `cleaned/categories.json` - 카테고리 정보

**설명**: 논문 분류 카테고리의 코드와 이름을 담고 있습니다.

**형식**:
```json
[
  {
    "code": "cs.AI",
    "name": "Artificial Intelligence"
  },
  {
    "code": "cs.CV",
    "name": "Computer Vision"
  }
]
```

**용도**: 
- 데이터베이스 Category 테이블 초기화
- 카테고리별 통계 생성

**데이터 개수**: 10개 카테고리

---

### 2. `cleaned/papers_dataset.json` - 원본 논문 데이터

**설명**: arXiv에서 수집한 논문들의 메타데이터입니다.

**형식**:
```json
[
  {
    "title": "논문 제목",
    "authors": "저자1, 저자2, 저자3",
    "summary": "논문 요약 내용...",
    "url": "https://arxiv.org/pdf/...",
    "published_at": "2024-01-15 10:30:00",
    "embedding": null,
    "category_code": "cs.AI",
    "category_name": "Artificial Intelligence"
  }
]
```

**필드 설명**:
- `title`: 논문 제목
- `authors`: 저자 목록 (쉼표로 구분)
- `summary`: 논문 요약문
- `url`: 논문 PDF 다운로드 링크
- `published_at`: 논문 게시일
- `embedding`: 임베딩 벡터 (초기값 null)
- `category_code`: 카테고리 코드 (예: "cs.AI")
- `category_name`: 카테고리 이름 (예: "Artificial Intelligence")

**데이터 개수**: 약 5,000개 논문

**용도**:
- 데이터베이스 Paper 테이블에 저장
- 임베딩 생성의 입력 데이터

---

### 3. `embedding/papers_with_embedding.json` - 임베딩 데이터

**설명**: 논문 요약문을 벡터로 변환한 결과입니다.

**형식**:
```json
[
  {
    "paper_id": 0,
    "title": "논문 제목",
    "summary": "논문 요약 내용...",
    "embedding": [0.123, -0.456, 0.789, ...]
  }
]
```

**필드 설명**:
- `paper_id`: 논문 고유 ID (arxiv_id 또는 인덱스)
- `title`: 논문 제목
- `summary`: 논문 요약문
- `embedding`: 1536차원 숫자 배열 (벡터)

**임베딩 벡터 특징**:
- 차원: 1536개의 실수(float)
- 모델: OpenAI `text-embedding-3-small`
- 용도: 유사 논문 검색, 의미 기반 추천

**데이터 개수**: papers_dataset.json과 동일

**용도**:
- 벡터 데이터베이스(pgvector) 저장
- 유사 논문 검색 기능

---

## 🔄 데이터 흐름

1. **수집** (`collect_arxiv.py`)
   ```
   arXiv API → papers_dataset.json
   ```

2. **정리** (수동 이동)
   ```
   papers_dataset.json → cleaned/papers_dataset.json
   ```

3. **임베딩 생성** (`embed_papers_summary.py`)
   ```
   cleaned/papers_dataset.json → embedding/papers_with_embedding.json
   ```

4. **데이터베이스 저장** (별도 스크립트)
   ```
   cleaned/categories.json → DB: Category 테이블
   cleaned/papers_dataset.json + embedding/ → DB: Paper 테이블
   ```

---

## 📊 데이터 통계

| 항목 | 값 |
|------|-----|
| 총 논문 수 | 약 5,000개 |
| 카테고리 수 | 10개 |
| 평균 요약 길이 | ~200-500자 |
| 임베딩 벡터 차원 | 1536 |
| 파일 크기 | categories.json: ~1KB<br>papers_dataset.json: ~8.5MB<br>papers_with_embedding.json: ~194MB (Git LFS) |

---

## ⚠️ 주의사항

### Git 관리
- **Git LFS 사용**: 대용량 임베딩 파일(194MB)은 Git LFS로 관리됩니다
- `fixtures/embedding/*` 파일은 자동으로 LFS 추적
- 처음 clone 시 `git lfs pull` 명령으로 실제 파일 다운로드
- 데이터 업데이트 시 의미있는 커밋 메시지 작성

**Git LFS 설정 확인:**
```bash
# LFS 추적 파일 확인
git lfs track

# LFS 파일 목록 확인
git lfs ls-files
```

### 파일 크기
- `categories.json`: ~1KB
- `papers_dataset.json`: ~8.5MB
- `papers_with_embedding.json`: ~194MB (Git LFS로 관리)

### 데이터 무결성
- JSON 형식이 깨지지 않도록 주의
- 수동 편집 시 JSON validator 사용 권장
- 데이터 변경 전 백업 권장

---

## 🛠️ 유용한 명령어

### 데이터 확인
```bash
# 논문 개수 확인
cat fixtures/cleaned/papers_dataset.json | jq '. | length'

# 첫 번째 논문 확인
cat fixtures/cleaned/papers_dataset.json | jq '.[0]'

# 카테고리별 논문 수
cat fixtures/cleaned/papers_dataset.json | jq 'group_by(.category_code) | map({category: .[0].category_code, count: length})'
```

### 파일 크기 확인
```bash
ls -lh fixtures/cleaned/
ls -lh fixtures/embedding/
```

### Git LFS 관리
```bash
# LFS 파일 다운로드
git lfs pull

# LFS 추적 파일 확인
git lfs ls-files

# LFS 상태 확인
git lfs status
```

---

## 📚 추가 정보

- arXiv API 문서: https://info.arxiv.org/help/api/index.html
- OpenAI Embeddings: https://platform.openai.com/docs/guides/embeddings
