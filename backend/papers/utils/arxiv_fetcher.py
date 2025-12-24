"""
arXiv 논문 전문 추출 유틸리티

arXiv PDF를 다운로드하여 전체 텍스트를 추출합니다.
"""

import logging
import re
import requests
import tempfile
from pathlib import Path
from typing import Optional
from documents.utils.pdf_extractor import extract_text_from_pdf

logger = logging.getLogger(__name__)


class ArxivFetcher:
    """arXiv 논문 PDF 다운로드 및 텍스트 추출"""

    def __init__(self):
        self.timeout = 30  # 다운로드 타임아웃 (초)
        self.max_retries = 3  # 재시도 횟수

    def extract_arxiv_id(self, url: str) -> Optional[str]:
        """
        URL에서 arXiv ID 추출

        Args:
            url: arXiv URL (예: https://arxiv.org/pdf/2512.13654v1)

        Returns:
            arXiv ID (예: 2512.13654v1) 또는 None
        """
        # arXiv URL 패턴 매칭
        patterns = [
            r'arxiv\.org/pdf/(\d+\.\d+(?:v\d+)?)',  # PDF URL
            r'arxiv\.org/abs/(\d+\.\d+(?:v\d+)?)',  # Abstract URL
            r'(\d{4}\.\d{4,5}(?:v\d+)?)',  # ID만
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)

        logger.warning(f"Could not extract arXiv ID from URL: {url}")
        return None

    def get_pdf_url(self, arxiv_id: str) -> str:
        """
        arXiv ID로 PDF URL 생성

        Args:
            arxiv_id: arXiv ID (예: 2512.13654v1)

        Returns:
            PDF URL
        """
        return f"https://arxiv.org/pdf/{arxiv_id}.pdf"

    def _remove_references_section(self, text: str) -> str:
        """
        텍스트에서 References 섹션 이후를 제거

        Args:
            text: 전체 텍스트

        Returns:
            References 이전까지의 텍스트
        """
        import re

        # References 섹션을 찾기 위한 패턴들
        # 패턴 설명:
        # - 줄바꿈 후 References/REFERENCES 단독으로 나타나는 경우
        # - 숫자나 특수문자 없이 독립된 섹션 헤더로 나타나는 경우
        patterns = [
            r'\n+\s*References\s*\n+',           # 가장 일반적인 형태
            r'\n+\s*REFERENCES\s*\n+',           # 대문자 버전
            r'\n+\s*Bibliography\s*\n+',         # Bibliography
            r'\n+\s*BIBLIOGRAPHY\s*\n+',         # 대문자 Bibliography
            r'\n+\s*Reference\s*\n+',            # Reference (단수형)
            r'\n+\s*REFERENCE\s*\n+',            # 대문자 Reference
            r'\n+References\n+',                 # 공백 없이
            r'\n+REFERENCES\n+',                 # 공백 없이 대문자
        ]

        earliest_position = len(text)  # 기본값: 텍스트 끝

        for pattern in patterns:
            # 텍스트의 후반부(50% 이후)에서만 검색 (본문의 "reference" 단어와 구분)
            search_start = len(text) // 2
            match = re.search(pattern, text[search_start:], re.IGNORECASE)
            if match:
                position = search_start + match.start()
                if position < earliest_position:
                    earliest_position = position
                    logger.info(f"Found references section at position {position}")

        if earliest_position < len(text):
            original_length = len(text)
            text = text[:earliest_position].strip()
            removed_length = original_length - len(text)
            logger.info(f"Removed {removed_length} characters after references section")
        else:
            logger.info("No references section found, keeping full text")

        return text

    def download_pdf(self, url: str) -> Optional[Path]:
        """
        arXiv PDF 다운로드

        Args:
            url: PDF URL

        Returns:
            다운로드된 임시 파일 경로 또는 None
        """
        for attempt in range(1, self.max_retries + 1):
            try:
                logger.info(f"Downloading PDF from {url} (attempt {attempt}/{self.max_retries})")

                headers = {
                    'User-Agent': 'Mozilla/5.0 (research paper summarizer bot)'
                }

                response = requests.get(url, headers=headers, timeout=self.timeout, stream=True)
                response.raise_for_status()

                # 임시 파일에 저장 (Docker 환경에서도 작동)
                temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf', dir='/tmp')
                temp_path = Path(temp_file.name)

                # 청크 단위로 다운로드
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        temp_file.write(chunk)

                temp_file.close()

                logger.info(f"Successfully downloaded PDF to {temp_path}")
                return temp_path

            except requests.RequestException as e:
                logger.warning(f"Download attempt {attempt} failed: {str(e)}")
                if attempt == self.max_retries:
                    logger.error(f"Failed to download PDF after {self.max_retries} attempts")
                    return None

        return None

    def fetch_full_text(self, paper_url: str) -> Optional[str]:
        """
        arXiv 논문의 전체 텍스트 추출

        Args:
            paper_url: 논문 URL (arXiv PDF 또는 abstract URL)

        Returns:
            추출된 전체 텍스트 또는 None

        Raises:
            Exception: PDF 다운로드 또는 텍스트 추출 실패
        """
        # arXiv ID 추출
        arxiv_id = self.extract_arxiv_id(paper_url)
        if not arxiv_id:
            raise ValueError(f"Invalid arXiv URL: {paper_url}")

        # PDF URL 생성
        pdf_url = self.get_pdf_url(arxiv_id)

        # PDF 다운로드
        pdf_path = self.download_pdf(pdf_url)
        if not pdf_path:
            raise Exception(f"Failed to download PDF from {pdf_url}")

        try:
            # PDF에서 텍스트 추출
            logger.info(f"Extracting text from PDF: {pdf_path}")
            result = extract_text_from_pdf(str(pdf_path))
            full_text = result['text']

            # References 섹션 이후 제거 (참고문헌은 요약에 불필요)
            full_text = self._remove_references_section(full_text)

            logger.info(
                f"Successfully extracted {len(full_text)} characters "
                f"from {result['page_count']} pages"
            )

            return full_text

        except Exception as e:
            logger.error(f"Failed to extract text from PDF: {str(e)}")
            raise Exception(f"PDF 텍스트 추출 실패: {str(e)}")

        finally:
            # 임시 파일 삭제
            try:
                if pdf_path and pdf_path.exists():
                    pdf_path.unlink()
                    logger.debug(f"Cleaned up temporary file: {pdf_path}")
            except Exception as e:
                logger.warning(f"Failed to delete temporary file: {str(e)}")


# 싱글톤 인스턴스
_fetcher = None


def get_fetcher() -> ArxivFetcher:
    """ArxivFetcher 싱글톤 인스턴스 반환"""
    global _fetcher
    if _fetcher is None:
        _fetcher = ArxivFetcher()
    return _fetcher


def fetch_arxiv_full_text(paper_url: str) -> Optional[str]:
    """
    편의 함수: arXiv 논문 전문 추출

    Args:
        paper_url: arXiv URL

    Returns:
        추출된 전체 텍스트
    """
    fetcher = get_fetcher()
    return fetcher.fetch_full_text(paper_url)
