"""
PDF 텍스트 추출 유틸리티

PyPDF2를 사용하여 PDF에서 텍스트를 추출합니다.
"""

import logging
from PyPDF2 import PdfReader
from typing import Dict, Any

logger = logging.getLogger(__name__)


class PDFExtractor:
    """PDF 텍스트 추출기"""

    @staticmethod
    def clean_text(text: str) -> str:
        """
        텍스트에서 문제가 되는 문자 제거

        Args:
            text: 원본 텍스트

        Returns:
            정제된 텍스트
        """
        # NUL 문자 제거 (PostgreSQL에서 저장 불가)
        text = text.replace('\x00', '')

        # 기타 제어 문자 제거 (선택적)
        # 줄바꿈(\n), 탭(\t), 캐리지 리턴(\r)은 유지
        text = ''.join(char for char in text if char.isprintable() or char in '\n\t\r ')

        return text

    def extract(self, file_path: str) -> Dict[str, Any]:
        """
        PDF 파일에서 텍스트 추출

        Args:
            file_path: PDF 파일 경로 (또는 파일 객체)

        Returns:
            dict: {
                'text': 추출된 전체 텍스트,
                'page_count': 페이지 수,
                'metadata': PDF 메타데이터
            }

        Raises:
            Exception: PDF 읽기 실패
        """
        try:
            logger.info(f"Extracting text from PDF: {file_path}")

            # PDF 읽기
            reader = PdfReader(file_path)
            page_count = len(reader.pages)

            # 모든 페이지 텍스트 추출
            text_parts = []
            for page_num, page in enumerate(reader.pages, start=1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        # NUL 문자 및 제어 문자 정제
                        page_text = self.clean_text(page_text)
                        text_parts.append(page_text)
                    logger.debug(f"Extracted page {page_num}/{page_count}")
                except Exception as e:
                    logger.warning(f"Failed to extract page {page_num}: {e}")
                    continue

            full_text = "\n\n".join(text_parts)

            # 메타데이터 추출
            metadata = {}
            if reader.metadata:
                try:
                    metadata = {
                        'title': reader.metadata.get('/Title', ''),
                        'author': reader.metadata.get('/Author', ''),
                        'subject': reader.metadata.get('/Subject', ''),
                        'creator': reader.metadata.get('/Creator', ''),
                    }
                except Exception as e:
                    logger.warning(f"Failed to extract metadata: {e}")

            logger.info(f"Successfully extracted {len(full_text)} characters from {page_count} pages")

            return {
                'text': full_text,
                'page_count': page_count,
                'metadata': metadata
            }

        except Exception as e:
            logger.error(f"Failed to extract PDF text: {str(e)}")
            raise Exception(f"PDF 텍스트 추출 중 오류가 발생했습니다: {str(e)}")


# 싱글톤 인스턴스
_extractor = None


def get_extractor() -> PDFExtractor:
    """PDFExtractor 싱글톤 인스턴스 반환"""
    global _extractor
    if _extractor is None:
        _extractor = PDFExtractor()
    return _extractor


def extract_text_from_pdf(file_path: str) -> Dict[str, Any]:
    """
    편의 함수: PDF 텍스트 추출

    Args:
        file_path: PDF 파일 경로

    Returns:
        추출 결과 딕셔너리
    """
    extractor = get_extractor()
    return extractor.extract(file_path)
