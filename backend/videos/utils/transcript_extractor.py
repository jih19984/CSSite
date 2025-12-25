"""
YouTube 자막 추출 유틸리티
youtube-transcript-api 1.2.3 버전 기준
"""

import logging
import os
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
)

logger = logging.getLogger(__name__)


class TranscriptExtractor:
    """YouTube 자막 추출기"""

    def __init__(self):
        # 프록시 설정 (환경 변수에서 가져오기)
        http_proxy = os.getenv("YOUTUBE_PROXY_HTTP")
        https_proxy = os.getenv("YOUTUBE_PROXY_HTTPS")

        proxy_config = None
        if http_proxy or https_proxy:
            proxy_config = GenericProxyConfig(
                http_url=http_proxy,
                https_url=https_proxy or http_proxy,
            )
            logger.info("YouTube proxy configured: http=%s, https=%s", http_proxy, https_proxy or http_proxy)

        # YouTubeTranscriptApi 인스턴스 생성
        self.ytt_api = YouTubeTranscriptApi(proxy_config=proxy_config)

    def extract(self, youtube_id: str, language: str = "en"):
        """
        YouTube 비디오 자막 추출
        """
        try:
            logger.info(
                "Extracting transcript | video=%s | language=%s",
                youtube_id,
                language,
            )

            # fetch 메서드 사용 (프록시는 생성자에서 설정됨)
            # 언어 코드 변형 포함 (en, en-US 등)
            fetched = self.ytt_api.fetch(
                youtube_id,
                languages=[language, "en-US", "en", "ko"],
            )

            # FetchedTranscript → raw data
            segments = fetched.to_raw_data()
            full_text = " ".join(s["text"] for s in segments)

            return {
                "text": full_text,
                "language": fetched.language_code,
                "segments": segments,
            }

        except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable):
            logger.exception("Transcript API error")
            raise

        except Exception as e:
            logger.exception("Unexpected error during transcript extraction")
            raise Exception(f"자막 추출 중 오류 발생: {e}")

    def get_available_languages(self, youtube_id: str):
        """
        사용 가능한 자막 언어 목록 반환
        """
        try:
            transcript_list = self.ytt_api.list(youtube_id)
            result = []

            for transcript in transcript_list:
                result.append(
                    {
                        "code": transcript.language_code,
                        "language": transcript.language,
                        "is_generated": transcript.is_generated,
                        "is_translatable": transcript.is_translatable,
                    }
                )

            return result

        except Exception as e:
            logger.exception("Failed to list transcripts")
            raise Exception(f"자막 언어 정보를 가져올 수 없습니다: {e}")


# 싱글톤
_extractor = None


def get_extractor() -> TranscriptExtractor:
    global _extractor
    if _extractor is None:
        _extractor = TranscriptExtractor()
    return _extractor


def extract_transcript(youtube_id: str, language: str = "en"):
    return get_extractor().extract(youtube_id, language)
