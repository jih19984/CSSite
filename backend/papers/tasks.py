"""
Papers 앱의 Celery 태스크

논문 요약 생성 등 시간이 오래 걸리는 작업을 비동기로 처리합니다.
"""

import logging
from celery import shared_task
from django.core.exceptions import ObjectDoesNotExist

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def generate_paper_summary_task(self, paper_id: int, level: str, use_full_text: bool = False):
    """
    논문 요약을 생성하는 비동기 태스크

    Args:
        paper_id: 논문 ID
        level: 요약 난이도 (basic/intermediate/advanced)
        use_full_text: 논문 전문 사용 여부

    Returns:
        dict: {
            'success': bool,
            'paper_id': int,
            'level': str,
            'summary_id': int (성공 시),
            'error': str (실패 시)
        }
    """
    from .models import Paper, PaperSummary
    from .utils import generate_summary, fetch_arxiv_full_text

    try:
        # 논문 조회
        try:
            paper = Paper.objects.get(id=paper_id)
        except ObjectDoesNotExist:
            logger.error(f"Paper {paper_id} not found")
            return {
                'success': False,
                'paper_id': paper_id,
                'level': level,
                'error': '논문을 찾을 수 없습니다.'
            }

        # PaperSummary 객체 생성 또는 조회
        summary, created = PaperSummary.objects.get_or_create(
            paper=paper,
            level=level,
            defaults={
                'generation_status': PaperSummary.GenerationStatus.PROCESSING,
                'use_full_text': use_full_text
            }
        )

        if not created:
            # 이미 존재하면 상태만 업데이트
            summary.generation_status = PaperSummary.GenerationStatus.PROCESSING
            summary.use_full_text = use_full_text
            summary.save(update_fields=['generation_status', 'use_full_text'])

        logger.info(f"Starting summary generation for paper {paper_id}, level {level}, use_full_text={use_full_text}")

        # full_text 준비
        full_text_content = None
        if use_full_text:
            # DB에 full_text가 있는지 확인
            if paper.full_text:
                logger.info("Using cached full_text from DB")
                full_text_content = paper.full_text
            else:
                # arXiv에서 PDF 다운로드 및 텍스트 추출
                logger.info(f"Fetching full text from arXiv: {paper.url}")
                try:
                    full_text_content = fetch_arxiv_full_text(paper.url)
                    # DB에 저장 (다음에 재사용)
                    paper.full_text = full_text_content
                    paper.save(update_fields=['full_text'])
                    logger.info(f"Saved full_text to DB ({len(full_text_content)} chars)")
                except Exception as e:
                    logger.warning(f"Failed to fetch full text: {str(e)}. Falling back to abstract.")
                    # full_text 추출 실패 시 abstract 사용
                    full_text_content = None

        # LLM 요약 생성
        generated_content = generate_summary(
            title=paper.title,
            summary=paper.summary,
            level=level,
            full_text=full_text_content
        )

        # 결과 저장
        summary.content = generated_content
        summary.generation_status = PaperSummary.GenerationStatus.COMPLETED
        summary.generation_error = ''
        summary.save(update_fields=['content', 'generation_status', 'generation_error'])

        logger.info(
            f"Successfully generated summary for paper {paper_id}, level {level} "
            f"({len(generated_content)} chars)"
        )

        return {
            'success': True,
            'paper_id': paper_id,
            'level': level,
            'summary_id': summary.id
        }

    except Exception as e:
        logger.error(f"Failed to generate summary for paper {paper_id}: {str(e)}", exc_info=True)

        # 재시도 로직
        if self.request.retries < self.max_retries:
            # 지수 백오프: 5초, 10초, 20초
            countdown = 5 * (2 ** self.request.retries)
            logger.info(f"Retrying in {countdown} seconds (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=e, countdown=countdown)

        # 최대 재시도 횟수 초과 시 실패로 표시
        try:
            summary = PaperSummary.objects.get(paper_id=paper_id, level=level)
            summary.generation_status = PaperSummary.GenerationStatus.FAILED
            summary.generation_error = str(e)
            summary.save(update_fields=['generation_status', 'generation_error'])
        except ObjectDoesNotExist:
            pass

        return {
            'success': False,
            'paper_id': paper_id,
            'level': level,
            'error': str(e)
        }
