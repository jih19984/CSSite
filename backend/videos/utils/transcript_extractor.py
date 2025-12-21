"""
YouTube 자막 추출 유틸리티

youtube-transcript-api를 사용하여 YouTube 비디오의 자막을 추출합니다.
"""
import logging
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable
)

logger = logging.getLogger(__name__)


class TranscriptExtractor:
    """YouTube 자막 추출기"""

    def __init__(self):
        """자막 추출기 초기화"""
        pass

    def extract(self, youtube_id, language='en'):
        """
        YouTube 비디오의 자막을 추출합니다.

        Args:
            youtube_id (str): YouTube 비디오 ID
            language (str): 자막 언어 코드 (기본값: 'en')

        Returns:
            dict: {
                'text': str,  # 전체 자막 텍스트
                'language': str,  # 사용된 언어 코드
                'segments': list  # 자막 세그먼트 리스트 (시간 정보 포함)
            }

        Raises:
            TranscriptsDisabled: 자막이 비활성화된 경우
            NoTranscriptFound: 요청한 언어의 자막이 없는 경우
            VideoUnavailable: 비디오를 사용할 수 없는 경우
            Exception: 기타 오류
        """
        try:
            logger.info(f"Extracting transcript for video: {youtube_id}, language: {language}")

            # 자막 리스트 가져오기
            transcript_list = YouTubeTranscriptApi.list_transcripts(youtube_id)

            # 요청한 언어의 자막 시도
            try:
                transcript = transcript_list.find_transcript([language])
                segments = transcript.fetch()
                used_language = language

            except NoTranscriptFound:
                # 요청한 언어가 없으면 사용 가능한 첫 번째 자막 사용
                logger.warning(f"Language '{language}' not found, using available transcript")

                # 자동 생성 자막 우선 시도
                try:
                    transcript = transcript_list.find_generated_transcript(['en', 'ko'])
                    segments = transcript.fetch()
                    used_language = transcript.language_code
                except NoTranscriptFound:
                    # 수동 자막 시도
                    transcript = transcript_list.find_manually_created_transcript(['en', 'ko'])
                    segments = transcript.fetch()
                    used_language = transcript.language_code

            # 자막 텍스트 결합
            full_text = ' '.join([segment['text'] for segment in segments])

            logger.info(
                f"Successfully extracted transcript: {len(full_text)} characters, "
                f"{len(segments)} segments, language: {used_language}"
            )

            return {
                'text': full_text,
                'language': used_language,
                'segments': segments
            }

        except TranscriptsDisabled:
            error_msg = f"자막이 비활성화된 비디오입니다: {youtube_id}"
            logger.error(error_msg)
            raise Exception(error_msg)

        except NoTranscriptFound:
            error_msg = f"자막을 찾을 수 없습니다: {youtube_id}"
            logger.error(error_msg)
            raise Exception(error_msg)

        except VideoUnavailable:
            error_msg = f"비디오를 사용할 수 없습니다: {youtube_id}"
            logger.error(error_msg)
            raise Exception(error_msg)

        except Exception as e:
            error_msg = f"자막 추출 중 오류 발생: {str(e)}"
            logger.error(error_msg)
            raise Exception(error_msg)

    def get_available_languages(self, youtube_id):
        """
        사용 가능한 자막 언어 목록을 반환합니다.

        Args:
            youtube_id (str): YouTube 비디오 ID

        Returns:
            list: 사용 가능한 언어 코드 리스트

        Raises:
            Exception: 자막 정보를 가져올 수 없는 경우
        """
        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(youtube_id)
            languages = []

            # 수동 생성 자막
            for transcript in transcript_list:
                if not transcript.is_generated:
                    languages.append({
                        'code': transcript.language_code,
                        'language': transcript.language,
                        'is_generated': False
                    })

            # 자동 생성 자막
            for transcript in transcript_list:
                if transcript.is_generated:
                    languages.append({
                        'code': transcript.language_code,
                        'language': transcript.language,
                        'is_generated': True
                    })

            return languages

        except Exception as e:
            logger.error(f"Failed to get available languages: {str(e)}")
            raise Exception(f"자막 언어 정보를 가져올 수 없습니다: {str(e)}")


# 싱글톤 인스턴스
_extractor = None


def get_extractor() -> TranscriptExtractor:
    """TranscriptExtractor 싱글톤 인스턴스 반환"""
    global _extractor
    if _extractor is None:
        _extractor = TranscriptExtractor()
    return _extractor


def extract_transcript(youtube_id, language='en'):
    """
    편의 함수: YouTube 자막 추출

    Args:
        youtube_id (str): YouTube 비디오 ID
        language (str): 자막 언어 코드 (기본값: 'en')

    Returns:
        dict: 추출된 자막 정보
    """
    extractor = get_extractor()
    return extractor.extract(youtube_id, language)
