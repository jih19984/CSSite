# Papers Utils

논문 관련 유틸리티 모음

## summary_generator.py

### 개요
GMS를 통한 OpenAI API를 사용하여 논문을 난이도별로 요약하는 유틸리티

### 주요 기능

#### `generate_summary(title, summary, level)`
논문 요약을 생성합니다.

**Parameters:**
- `title` (str): 논문 제목
- `summary` (str): 논문 원본 요약문
- `level` (str): 난이도
  - `basic`: 초급 (초등학생 수준)
  - `intermediate`: 중급 (대학생 수준)
  - `advanced`: 고급 (연구자 수준)

**Returns:**
- `str`: 생성된 요약 텍스트

**Raises:**
- `ValueError`: 잘못된 level 값
- `Exception`: API 호출 실패

### 사용 예시

```python
from papers.utils import generate_summary

# 기본 수준 요약 생성
summary_text = generate_summary(
    title="Attention Is All You Need",
    summary="The dominant sequence transduction models...",
    level="basic"
)
print(summary_text)
```

### 난이도별 특징

#### Basic (초급)
- 전문 용어 최소화
- 일상적인 비유 사용
- 3-5문단
- 초등학생도 이해 가능

#### Intermediate (중급)
- 기본 전문 용어 사용
- 방법론과 접근법 설명
- 5-7문단
- 대학생 수준

#### Advanced (고급)
- 전문 용어 정확히 사용
- 기술적 세부사항 포함
- 실험 설계 및 결과 분석
- 7-10문단
- 연구자 수준

### 환경 설정

`.env` 파일에 GMS 키 필요:
```
GMS_KEY=your-gms-key-here
```

**참고**: SSAFY GMS 게이트웨이를 통해 OpenAI API에 접근합니다.

### 비용 최적화

- 모델: `gpt-4o-mini` 사용 (비용 효율적)
- 타임아웃: 30초
- 최대 토큰: 2000

### 로깅

모든 요약 생성 과정은 로그로 기록됩니다:
```python
import logging
logger = logging.getLogger(__name__)
```

### 싱글톤 패턴

`SummaryGenerator`는 싱글톤으로 관리되어 메모리 효율적입니다.

```python
# 내부적으로 싱글톤 인스턴스 사용
generator = get_generator()
```
