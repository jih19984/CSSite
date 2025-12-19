# 📝 Tests (테스트 디렉토리)

이 폴더는 프로젝트의 다양한 기능을 테스트하기 위한 스크립트와 샘플 데이터를 포함합니다.

## 📁 폴더 구조

```
tests/
├── pdf_samples/              # 테스트용 PDF 파일
│   └── sample_paper.pdf     # (여기에 테스트할 논문 PDF를 넣으세요)
│
├── output/                   # 테스트 결과 출력 파일
│   └── cleaned_text.txt     # 정제된 텍스트 결과
│
└── test_pdf_text_cleaner.py  # PDF 텍스트 정제 테스트 스크립트
```

---

## 🧪 PDF 텍스트 정제 테스트

### 목적
사용자가 업로드한 PDF 파일에서 텍스트를 추출하고 정제하는 로직을 테스트합니다.

### 정제 작업
1. **References 섹션 제거**: 참고문헌 섹션 이후의 내용 제거
2. **수식 라인 제거**: LaTeX 수식 및 수학 기호가 많은 라인 제거
3. **그림 캡션 제거**: Figure, Table, Algorithm 캡션 제거
4. **짧은 문단 제거**: 50자 미만의 짧은 문단 제거

### 사용 방법

#### 1. 의존성 설치
```bash
pip install PyPDF2
```

#### 2. 테스트 PDF 파일 준비
- `tests/pdf_samples/` 폴더에 테스트할 논문 PDF 파일을 `sample_paper.pdf` 이름으로 저장

#### 3. 스크립트 실행
```bash
cd /Users/inho/Desktop/cssite/cssite
python tests/test_pdf_text_cleaner.py
```

#### 4. 결과 확인
- 정제된 텍스트는 `tests/output/cleaned_text.txt`에 저장됩니다
- 콘솔에서 처리 과정과 결과 미리보기를 확인할 수 있습니다

---

## 🔧 스크립트 커스터마이징

### 최소 문단 길이 조정
`test_pdf_text_cleaner.py`의 `remove_short_paragraphs()` 함수에서 `min_length` 파라미터를 조정:

```python
text = remove_short_paragraphs(text, min_length=100)  # 100자로 변경
```

### 다른 PDF 파일 테스트
스크립트 하단의 경로를 변경:

```python
TEST_PDF_PATH = "tests/pdf_samples/your_paper.pdf"
```

---

## 📌 주의사항

- PDF 파일의 품질에 따라 텍스트 추출 결과가 달라질 수 있습니다
- 스캔된 PDF는 OCR이 필요할 수 있습니다
- 정제 로직은 일반적인 학술 논문 형식을 기준으로 작성되었습니다

---

## 🚀 다음 단계

테스트가 성공적으로 완료되면:
1. `scripts/` 폴더에 프로덕션용 PDF 처리 스크립트 작성
2. Django 백엔드와 통합
3. 사용자 업로드 기능 구현
