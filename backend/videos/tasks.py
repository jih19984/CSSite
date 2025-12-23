"""
Videos 앱의 Celery 태스크

YouTube 자막 추출 및 요약 생성을 비동기로 처리합니다.
"""

import logging
from celery import shared_task
from django.core.exceptions import ObjectDoesNotExist

logger = logging.getLogger(__name__)


@shared_task(bind=True, max_retries=3)
def extract_transcript_task(self, video_id: int, language: str = 'en'):
    """
    YouTube 자막 추출 비동기 태스크

    Args:
        video_id: Video 모델 ID
        language: 자막 언어 코드 (기본값: en)

    Returns:
        dict: {
            'success': bool,
            'video_id': int,
            'transcript_id': int (성공 시),
            'error': str (실패 시)
        }
    """
    from .models import Video, VideoTranscript
    from .utils.transcript_extractor import extract_transcript

    try:
        # Video 조회
        try:
            video = Video.objects.get(id=video_id)
        except ObjectDoesNotExist:
            logger.error(f"Video {video_id} not found")
            return {
                'success': False,
                'video_id': video_id,
                'error': 'Video를 찾을 수 없습니다.'
            }

        # VideoTranscript 객체 생성 또는 조회
        transcript_obj, created = VideoTranscript.objects.get_or_create(
            video=video,
            defaults={
                'extraction_status': VideoTranscript.ExtractionStatus.PROCESSING,
                'language': language
            }
        )

        if not created:
            # 이미 존재하면 상태만 업데이트
            transcript_obj.extraction_status = VideoTranscript.ExtractionStatus.PROCESSING
            transcript_obj.language = language
            transcript_obj.save(update_fields=['extraction_status', 'language'])

        logger.info(f"Starting transcript extraction for video {video_id}, language={language}")

        # YouTube 자막 추출
        result = extract_transcript(video.youtube_id, language)
        raw_transcript = result['text']
        detected_language = result['language']

        # 결과 저장
        transcript_obj.raw_transcript = raw_transcript
        transcript_obj.language = detected_language
        transcript_obj.extraction_status = VideoTranscript.ExtractionStatus.COMPLETED
        transcript_obj.extraction_error = ''
        transcript_obj.save(update_fields=[
            'raw_transcript', 'language', 'extraction_status', 'extraction_error'
        ])

        logger.info(
            f"Successfully extracted transcript for video {video_id} "
            f"({len(raw_transcript)} chars, language={detected_language})"
        )

        return {
            'success': True,
            'video_id': video_id,
            'transcript_id': transcript_obj.id,
            'language': detected_language
        }

    except Exception as e:
        logger.error(f"Failed to extract transcript for video {video_id}: {str(e)}", exc_info=True)

        # 재시도 로직
        if self.request.retries < self.max_retries:
            # 지수 백오프: 5초, 10초, 20초
            countdown = 5 * (2 ** self.request.retries)
            logger.info(f"Retrying in {countdown} seconds (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=e, countdown=countdown)

        # 최대 재시도 횟수 초과 시 실패로 표시
        try:
            transcript_obj = VideoTranscript.objects.get(video_id=video_id)
            transcript_obj.extraction_status = VideoTranscript.ExtractionStatus.FAILED
            transcript_obj.extraction_error = str(e)
            transcript_obj.save(update_fields=['extraction_status', 'extraction_error'])
        except ObjectDoesNotExist:
            pass

        return {
            'success': False,
            'video_id': video_id,
            'error': str(e)
        }


@shared_task(bind=True, max_retries=3)
def generate_transcript_summary_task(self, transcript_id: int, level: str):
    """
    자막 요약 생성 비동기 태스크

    Args:
        transcript_id: VideoTranscript 모델 ID
        level: 요약 난이도 (basic/intermediate/advanced)

    Returns:
        dict: {
            'success': bool,
            'transcript_id': int,
            'level': str,
            'summary_id': int (성공 시),
            'error': str (실패 시)
        }
    """
    from .models import VideoTranscript, TranscriptSummary
    from .utils.transcript_summary import generate_summary

    try:
        # VideoTranscript 조회
        try:
            transcript = VideoTranscript.objects.select_related('video').get(id=transcript_id)
        except ObjectDoesNotExist:
            logger.error(f"VideoTranscript {transcript_id} not found")
            return {
                'success': False,
                'transcript_id': transcript_id,
                'level': level,
                'error': 'VideoTranscript를 찾을 수 없습니다.'
            }

        # TranscriptSummary 객체 생성 또는 조회
        summary, created = TranscriptSummary.objects.get_or_create(
            transcript=transcript,
            level=level,
            defaults={
                'generation_status': TranscriptSummary.GenerationStatus.PROCESSING
            }
        )

        if not created:
            # 이미 존재하면 상태만 업데이트
            summary.generation_status = TranscriptSummary.GenerationStatus.PROCESSING
            summary.save(update_fields=['generation_status'])

        logger.info(f"Starting summary generation for transcript {transcript_id}, level {level}")

        # LLM 요약 생성
        generated_content = generate_summary(
            title=transcript.video.title,
            transcript=transcript.raw_transcript,
            level=level
        )

        # 결과 저장
        summary.content = generated_content
        summary.generation_status = TranscriptSummary.GenerationStatus.COMPLETED
        summary.generation_error = ''
        summary.save(update_fields=['content', 'generation_status', 'generation_error'])

        logger.info(
            f"Successfully generated summary for transcript {transcript_id}, level {level} "
            f"({len(generated_content)} chars)"
        )

        return {
            'success': True,
            'transcript_id': transcript_id,
            'level': level,
            'summary_id': summary.id
        }

    except Exception as e:
        logger.error(
            f"Failed to generate summary for transcript {transcript_id}: {str(e)}",
            exc_info=True
        )

        # 재시도 로직
        if self.request.retries < self.max_retries:
            # 지수 백오프: 5초, 10초, 20초
            countdown = 5 * (2 ** self.request.retries)
            logger.info(f"Retrying in {countdown} seconds (attempt {self.request.retries + 1}/{self.max_retries})")
            raise self.retry(exc=e, countdown=countdown)

        # 최대 재시도 횟수 초과 시 실패로 표시
        try:
            summary = TranscriptSummary.objects.get(transcript_id=transcript_id, level=level)
            summary.generation_status = TranscriptSummary.GenerationStatus.FAILED
            summary.generation_error = str(e)
            summary.save(update_fields=['generation_status', 'generation_error'])
        except ObjectDoesNotExist:
            pass

        return {
            'success': False,
            'transcript_id': transcript_id,
            'level': level,
            'error': str(e)
        }
