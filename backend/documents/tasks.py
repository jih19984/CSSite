"""
Documents 앱의 Celery 태스크

PDF 텍스트 추출 등 시간이 오래 걸리는 작업을 비동기로 처리합니다.
"""

import logging
from celery import shared_task
from django.core.exceptions import ObjectDoesNotExist

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def extract_text_task(self, document_id: int):
    """
    PDF에서 텍스트를 추출하는 비동기 태스크

    Args:
        document_id: 문서 ID

    Returns:
        dict: {
            'success': bool,
            'document_id': int,
            'page_count': int (성공 시),
            'error': str (실패 시)
        }
    """
    from .models import Document
    from .utils import extract_text_from_pdf

    try:
        # 문서 조회
        try:
            document = Document.objects.get(id=document_id)
        except ObjectDoesNotExist:
            logger.error(f"Document {document_id} not found")
            return {
                'success': False,
                'document_id': document_id,
                'error': '문서를 찾을 수 없습니다.'
            }

        # 상태를 '처리 중'으로 변경
        document.extraction_status = Document.ExtractionStatus.PROCESSING
        document.save(update_fields=['extraction_status'])

        logger.info(f"Starting text extraction for document {document_id}")

        # PDF 텍스트 추출
        extraction_result = extract_text_from_pdf(document.file.path)

        # 결과 저장
        document.extracted_text = extraction_result['text']
        document.page_count = extraction_result['page_count']
        document.extraction_status = Document.ExtractionStatus.COMPLETED
        document.extraction_error = ''
        document.save(update_fields=[
            'extracted_text',
            'page_count',
            'extraction_status',
            'extraction_error'
        ])

        logger.info(
            f"Successfully extracted text from document {document_id} "
            f"({extraction_result['page_count']} pages, "
            f"{len(extraction_result['text'])} characters)"
        )

        return {
            'success': True,
            'document_id': document_id,
            'page_count': extraction_result['page_count']
        }

    except Exception as e:
        logger.error(f"Failed to extract text from document {document_id}: {str(e)}", exc_info=True)

        # 재시도 로직
        if self.request.retries < self.max_retries:
            # 지수 백오프: 2초, 4초, 8초
            countdown = 2 ** self.request.retries
            logger.info(f"Retrying in {countdown} seconds (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=e, countdown=countdown)

        # 최대 재시도 횟수 초과 시 실패로 표시
        try:
            document = Document.objects.get(id=document_id)
            document.extraction_status = Document.ExtractionStatus.FAILED
            document.extraction_error = str(e)
            document.save(update_fields=['extraction_status', 'extraction_error'])
        except ObjectDoesNotExist:
            pass

        return {
            'success': False,
            'document_id': document_id,
            'error': str(e)
        }
