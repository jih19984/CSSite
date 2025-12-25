"""
YouTube 자막 추출 유틸리티
youtube-transcript-api 1.2.3 버전 기준

Webshare residential proxy 사용 (자동 로테이션)
"""

import logging
import os
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import WebshareProxyConfig
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    RequestBlocked,
)

logger = logging.getLogger(__name__)

# Webshare 인증 정보 (환경변수에서 가져오거나 기본값 사용)
WEBSHARE_USERNAME = os.getenv("WEBSHARE_PROXY_USERNAME", "")
WEBSHARE_PASSWORD = os.getenv("WEBSHARE_PROXY_PASSWORD", "")


class TranscriptExtractor:
    """YouTube 자막 추출기"""

    def __init__(self):
        # Webshare residential proxy 설정 (자동 로테이션)
        self.proxy_config = WebshareProxyConfig(
            proxy_username=WEBSHARE_USERNAME,
            proxy_password=WEBSHARE_PASSWORD,
        )

        logger.info(f"Initialized with Webshare residential proxy (auto-rotating)")

        # 초기에는 프록시 없이 시작 (서버 IP 먼저 시도)
        self.ytt_api = YouTubeTranscriptApi(proxy_config=None)
        self._using_proxy = False

    def extract(self, youtube_id: str, language: str = "en", max_retries: int = 12):
        """
        YouTube 비디오 자막 추출 (Webshare residential proxy 자동 로테이션)

        전략:
        - 처음 2번: 서버 IP로 직접 시도 (프록시 없이)
        - 3번째부터: Webshare residential proxy 사용 (자동 IP 로테이션)

        Args:
            youtube_id: YouTube 비디오 ID
            language: 자막 언어 코드
            max_retries: IP 차단 시 최대 재시도 횟수 (기본 12 = 직접 2회 + 프록시 10회)
        """
        last_error = None
        use_proxy_after_attempt = 2  # 2번 실패 후부터 프록시 사용

        for attempt in range(max_retries):
            try:
                # 프록시 사용 여부 결정
                use_proxy = attempt >= use_proxy_after_attempt

                # 프록시 전환
                if use_proxy and not self._using_proxy:
                    # Webshare residential proxy 활성화 (자동 로테이션)
                    logger.info(f"Enabling Webshare residential proxy (auto-rotating)")
                    self.ytt_api = YouTubeTranscriptApi(proxy_config=self.proxy_config)
                    self._using_proxy = True
                elif not use_proxy and self._using_proxy:
                    # 프록시 비활성화 (직접 연결로 복귀)
                    logger.info(f"Attempt {attempt + 1}: Using direct connection (server IP)")
                    self.ytt_api = YouTubeTranscriptApi(proxy_config=None)
                    self._using_proxy = False

                logger.info(
                    "Extracting transcript (attempt %d/%d) | video=%s | language=%s | method=%s",
                    attempt + 1,
                    max_retries,
                    youtube_id,
                    language,
                    "webshare_proxy" if use_proxy else "direct"
                )

                # fetch 메서드 사용
                fetched = self.ytt_api.fetch(
                    youtube_id,
                    languages=[language, "en-US", "en", "ko"],
                )

                # FetchedTranscript → raw data
                segments = fetched.to_raw_data()
                full_text = " ".join(s["text"] for s in segments)

                logger.info(f"Successfully extracted transcript on attempt {attempt + 1}")
                return {
                    "text": full_text,
                    "language": fetched.language_code,
                    "segments": segments,
                }

            except RequestBlocked as e:
                last_error = e
                logger.warning(f"Request blocked on attempt {attempt + 1}/{max_retries}")

                # 마지막 시도가 아니면 재시도
                if attempt < max_retries - 1:
                    if attempt >= use_proxy_after_attempt:
                        # Webshare proxy 사용 중 - Webshare가 자동으로 다음 IP 할당
                        logger.info("Request blocked, Webshare will rotate to next IP on retry...")
                    else:
                        # 직접 연결 실패, 다음은 Webshare proxy 사용
                        logger.info(f"Direct connection blocked, will try with Webshare proxy on attempt {attempt + 2}")
                    continue
                else:
                    logger.error("Max retries reached, request still blocked")
                    raise

            except (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable):
                # 이런 에러는 재시도해도 소용없음
                logger.exception("Transcript API error (no retry)")
                raise

            except Exception as e:
                last_error = e
                logger.exception("Unexpected error during transcript extraction")
                raise Exception(f"자막 추출 중 오류 발생: {e}")

        # 모든 재시도 실패
        if last_error:
            raise last_error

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
