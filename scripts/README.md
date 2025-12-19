# 📂 Scripts (스크립트)

이 폴더에는 논문 데이터를 수집하고 처리하는 **Python 스크립트**들이 들어있습니다.

---

## 📋 파일 목록

### 1. `collect_arxiv.py` - 논문 데이터 수집
**용도**: arXiv에서 컴퓨터 과학 논문을 자동으로 수집합니다.

**실행 방법**:
```bash
python scripts/collect_arxiv.py
```

**결과물**:
- `categories.json` - 카테고리 정보 (프로젝트 루트에 생성)
- `papers_dataset.json` - 수집된 논문 데이터 (프로젝트 루트에 생성)

**수집 카테고리** (총 10개):
- cs.IR (정보 검색)
- cs.DS (자료구조 및 알고리즘)
- cs.AI (인공지능)
- cs.CV (컴퓨터 비전)
- cs.LG (머신러닝)
- cs.CL (자연어 처리)
- cs.HC (인간-컴퓨터 상호작용)
- cs.DB (데이터베이스)
- cs.NE (신경망 및 진화 컴퓨팅)
- cs.DC (분산/병렬/클러스터 컴퓨팅)

---

### 2. `embedding_client.py` - 임베딩 API 클라이언트
**용도**: 텍스트를 벡터(숫자 배열)로 변환하는 API 클라이언트입니다.

**기능**:
- OpenAI의 `text-embedding-3-small` 모델 사용
- SSAFY GMS를 통한 API 호출
- 텍스트를 1536차원 벡터로 변환

**사용 예시**:
```python
from embedding_client import get_embedding

# 텍스트를 벡터로 변환
vector = get_embedding("This is a sample text")
print(len(vector))  # 1536
```

**필수 설정**:
- 프로젝트 루트에 `.env` 파일 필요
- `.env`에 `GMS_KEY=your_key_here` 추가

---

### 3. `embed_papers_summary.py` - 논문 임베딩 생성
**용도**: 수집된 논문의 요약문을 벡터로 변환하여 저장합니다.

**실행 방법**:
```bash
python scripts/embed_papers_summary.py
```

**입력 파일**:
- `fixtures/cleaned/papers_dataset.json`

**출력 파일**:
- `fixtures/embedding/papers_with_embedding.json`

**처리 내용**:
- 각 논문의 요약(summary)을 읽음
- `embedding_client`를 사용하여 벡터로 변환
- 논문 정보 + 임베딩 벡터를 JSON으로 저장

---

## 🔄 실행 순서

1. **환경 설정**
   ```bash
   # 가상환경 활성화
   source venv/bin/activate
   
   # 필요한 라이브러리 설치
   pip install arxiv requests python-dotenv
   
   # .env 파일에 GMS_KEY 설정
   echo "GMS_KEY=your_key_here" > .env
   ```

2. **논문 수집** (약 1-2시간 소요)
   ```bash
   python scripts/collect_arxiv.py
   ```

3. **데이터 정리** (수동)
   - 생성된 `papers_dataset.json`을 `fixtures/cleaned/`로 이동

4. **임베딩 생성**
   ```bash
   python scripts/embed_papers_summary.py
   ```

---

## 📝 주의사항

- **API 속도 제한**: 각 스크립트는 서버 보호를 위해 자동으로 딜레이를 포함합니다
- **환경 변수**: `.env` 파일은 절대 Git에 커밋하지 마세요
- **테스트**: 처음 실행 시 작은 데이터셋(100개)으로 테스트 권장

---

## 🛠️ 문제 해결

### ImportError: No module named 'arxiv'
```bash
pip install arxiv
```

### 환경 변수를 찾을 수 없음
- `.env` 파일이 프로젝트 루트에 있는지 확인
- `python-dotenv` 설치 확인: `pip install python-dotenv`

### API 오류 (401 Unauthorized)
- `.env` 파일의 `GMS_KEY` 값이 올바른지 확인
