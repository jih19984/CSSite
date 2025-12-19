"""
PDF 텍스트 정제 테스트 스크립트

이 스크립트는 PDF 파일에서 텍스트를 추출하고 정제하는 로직을 테스트합니다.

정제 작업:
1. References section 제거
2. 수식 라인 제거
3. 그림 캡션 제거
4. 너무 짧은 문단 제거
"""

import os
import re
import PyPDF2
from pathlib import Path


def extract_text_from_pdf(pdf_path):
    """
    PDF 파일에서 텍스트 추출
    
    Args:
        pdf_path (str): PDF 파일 경로
    
    Returns:
        str: 추출된 텍스트
    """
    text = ""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text()
        return text
    except Exception as e:
        print(f"PDF 텍스트 추출 오류: {e}")
        return ""


def remove_references_section(text):
    """
    References 섹션 제거
    
    Args:
        text (str): 원본 텍스트
    
    Returns:
        str: References 제거된 텍스트
    """
    # References, REFERENCES, Bibliography 등 다양한 패턴 매칭
    patterns = [
        r'\n\s*References\s*\n',
        r'\n\s*REFERENCES\s*\n',
        r'\n\s*Bibliography\s*\n',
        r'\n\s*BIBLIOGRAPHY\s*\n',
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            # References 섹션 이전까지만 반환
            text = text[:match.start()]
            break
    
    return text


def remove_math_lines(text):
    """
    수식 라인 제거
    
    Args:
        text (str): 원본 텍스트
    
    Returns:
        str: 수식 라인이 제거된 텍스트
    """
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        # 수식 패턴: $...$, $$...$$, \begin{equation}, 등
        # 다수의 수학 기호가 포함된 라인
        math_patterns = [
            r'\$.*\$',  # $로 감싸진 수식
            r'\\begin\{equation\}',  # LaTeX equation
            r'\\end\{equation\}',
            r'\\begin\{align\}',
            r'\\end\{align\}',
        ]
        
        is_math_line = False
        for pattern in math_patterns:
            if re.search(pattern, line):
                is_math_line = True
                break
        
        # 수식 기호가 많은 라인 제거 (예: α, β, ∑, ∫, 등)
        math_symbols = ['∑', '∫', '∂', '∇', '≈', '≤', '≥', '∈', '∉', '⊂', '⊃', '∪', '∩']
        symbol_count = sum(line.count(symbol) for symbol in math_symbols)
        
        if not is_math_line and symbol_count < 3:
            cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)


def remove_figure_captions(text):
    """
    그림 캡션 제거
    
    Args:
        text (str): 원본 텍스트
    
    Returns:
        str: 그림 캡션이 제거된 텍스트
    """
    # Figure, Fig., Table 등으로 시작하는 캡션 라인 제거
    caption_patterns = [
        r'^Figure\s+\d+[:\.].*$',
        r'^Fig\.\s+\d+[:\.].*$',
        r'^Table\s+\d+[:\.].*$',
        r'^Algorithm\s+\d+[:\.].*$',
    ]
    
    lines = text.split('\n')
    cleaned_lines = []
    
    for line in lines:
        is_caption = False
        for pattern in caption_patterns:
            if re.match(pattern, line.strip(), re.IGNORECASE):
                is_caption = True
                break
        
        if not is_caption:
            cleaned_lines.append(line)
    
    return '\n'.join(cleaned_lines)


def remove_short_paragraphs(text, min_length=50):
    """
    너무 짧은 문단 제거
    
    Args:
        text (str): 원본 텍스트
        min_length (int): 최소 문단 길이 (기본값: 50자)
    
    Returns:
        str: 짧은 문단이 제거된 텍스트
    """
    # 빈 줄로 문단 구분
    paragraphs = text.split('\n\n')
    cleaned_paragraphs = []
    
    for para in paragraphs:
        # 공백 제거 후 길이 확인
        para_stripped = para.strip()
        if len(para_stripped) >= min_length:
            cleaned_paragraphs.append(para_stripped)
    
    return '\n\n'.join(cleaned_paragraphs)


def clean_pdf_text(pdf_path, output_path=None):
    """
    PDF 텍스트를 추출하고 정제
    
    Args:
        pdf_path (str): PDF 파일 경로
        output_path (str, optional): 정제된 텍스트 저장 경로
    
    Returns:
        str: 정제된 텍스트
    """
    print(f"\n{'='*60}")
    print(f"PDF 파일 처리 중: {pdf_path}")
    print(f"{'='*60}\n")
    
    # 1. PDF에서 텍스트 추출
    print("1. PDF에서 텍스트 추출 중...")
    text = extract_text_from_pdf(pdf_path)
    print(f"   - 추출된 텍스트 길이: {len(text)} 자")
    
    # 2. References 섹션 제거
    print("\n2. References 섹션 제거 중...")
    text = remove_references_section(text)
    print(f"   - 처리 후 텍스트 길이: {len(text)} 자")
    
    # 3. 수식 라인 제거
    print("\n3. 수식 라인 제거 중...")
    text = remove_math_lines(text)
    print(f"   - 처리 후 텍스트 길이: {len(text)} 자")
    
    # 4. 그림 캡션 제거
    print("\n4. 그림 캡션 제거 중...")
    text = remove_figure_captions(text)
    print(f"   - 처리 후 텍스트 길이: {len(text)} 자")
    
    # 5. 짧은 문단 제거
    print("\n5. 짧은 문단 제거 중...")
    text = remove_short_paragraphs(text, min_length=50)
    print(f"   - 처리 후 텍스트 길이: {len(text)} 자")
    
    # 6. 결과 저장
    if output_path:
        print(f"\n6. 결과를 {output_path}에 저장 중...")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        print("   - 저장 완료!")
    
    print(f"\n{'='*60}")
    print("정제 작업 완료!")
    print(f"{'='*60}\n")
    
    return text


if __name__ == "__main__":
    # 테스트할 PDF 파일 경로 (여기에 실제 PDF 파일을 넣으세요)
    TEST_PDF_PATH = "tests/pdf_samples/sample_paper.pdf"
    OUTPUT_TEXT_PATH = "tests/output/cleaned_text.txt"
    
    # PDF 파일 존재 확인
    if os.path.exists(TEST_PDF_PATH):
        cleaned_text = clean_pdf_text(TEST_PDF_PATH, OUTPUT_TEXT_PATH)
        
        # 정제된 텍스트 미리보기 (처음 500자)
        print("\n[정제된 텍스트 미리보기 (처음 500자)]")
        print("-" * 60)
        print(cleaned_text[:500])
        print("-" * 60)
    else:
        print(f"\n⚠️  테스트 PDF 파일이 없습니다: {TEST_PDF_PATH}")
        print(f"   '{TEST_PDF_PATH}' 경로에 테스트할 PDF 파일을 넣어주세요.")
