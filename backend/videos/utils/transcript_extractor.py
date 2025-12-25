"""
YouTube 자막 추출 유틸리티
youtube-transcript-api 1.2.3 버전 기준
"""

import logging
import os
import time
import requests
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.proxies import GenericProxyConfig
from youtube_transcript_api._errors import (
    TranscriptsDisabled,
    NoTranscriptFound,
    VideoUnavailable,
    RequestBlocked,
)

logger = logging.getLogger(__name__)


class TranscriptExtractor:
    """YouTube 자막 추출기"""

    def __init__(self):
        # 프록시 설정 (환경 변수에서 가져오기)
        # SOCKS5 프록시 직접 지원 (Tor)
        self.socks_proxy = os.getenv("YOUTUBE_PROXY_SOCKS5")  # socks5://tor:9050
        self.http_proxy = os.getenv("YOUTUBE_PROXY_HTTP")
        self.https_proxy = os.getenv("YOUTUBE_PROXY_HTTPS")

        proxy_config = None
        if self.socks_proxy:
            # SOCKS5 프록시 사용 (Tor 직접 연결)
            proxy_config = GenericProxyConfig(
                http_url=self.socks_proxy,
                https_url=self.socks_proxy,
            )
            logger.info("YouTube SOCKS5 proxy configured: %s", self.socks_proxy)
        elif self.http_proxy or self.https_proxy:
            # HTTP 프록시 사용 (Privoxy)
            proxy_config = GenericProxyConfig(
                http_url=self.http_proxy,
                https_url=self.https_proxy or self.http_proxy,
            )
            logger.info("YouTube HTTP proxy configured: http=%s, https=%s", self.http_proxy, self.https_proxy or self.http_proxy)

        # YouTubeTranscriptApi 인스턴스 생성
        self.ytt_api = YouTubeTranscriptApi(proxy_config=proxy_config)

    def _renew_tor_circuit(self):
        """Tor 회로를 강제로 새로 생성"""
        try:
            import socket
            # Tor control port에 NEWNYM 신호 보내기
            logger.info("Sending NEWNYM signal to Tor...")

            # Tor control port 연결 (기본: 9051)
            tor_host = os.getenv("TOR_CONTROL_HOST", "tor")
            tor_port = int(os.getenv("TOR_CONTROL_PORT", "9051"))

            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((tor_host, tor_port))
                s.send(b"AUTHENTICATE\r\n")
                response = s.recv(1024)
                logger.debug(f"Auth response: {response}")

                s.send(b"SIGNAL NEWNYM\r\n")
                response = s.recv(1024)
                logger.info(f"NEWNYM response: {response}")

            # 새 회로가 설정될 때까지 대기
            time.sleep(5)
            logger.info("Tor circuit renewed successfully")
            return True
        except Exception as e:
            logger.warning(f"Failed to renew Tor circuit via control port: {e}")
            # Fallback: 단순 대기
            logger.info("Falling back to simple wait...")
            time.sleep(5)
            return False

    def extract(self, youtube_id: str, language: str = "en", max_retries: int = 10):
        """
        YouTube 비디오 자막 추출 (프록시 회로 변경하며 재시도)

        전략:
        - 처음 2번: 서버 IP로 직접 시도 (프록시 없이)
        - 3번째부터: Tor 프록시 사용 + 회로 갱신

        Args:
            youtube_id: YouTube 비디오 ID
            language: 자막 언어 코드
            max_retries: IP 차단 시 최대 재시도 횟수
        """
        last_error = None
        use_proxy_after_attempt = 2  # 2번 실패 후부터 프록시 사용

        for attempt in range(max_retries):
            try:
                # 프록시 사용 여부 결정
                use_proxy = attempt >= use_proxy_after_attempt

                if use_proxy and not self.ytt_api.proxies:
                    # 프록시 활성화 (처음에는 없었지만 이제 추가)
                    logger.info(f"Attempt {attempt + 1}: Enabling Tor proxy")
                    proxy_config = GenericProxyConfig(
                        http_url=self.http_proxy,
                        https_url=self.https_proxy or self.http_proxy,
                    )
                    self.ytt_api = YouTubeTranscriptApi(proxy_config=proxy_config)
                elif not use_proxy and self.ytt_api.proxies:
                    # 프록시 비활성화 (다시 직접 연결)
                    logger.info(f"Attempt {attempt + 1}: Using direct connection (no proxy)")
                    self.ytt_api = YouTubeTranscriptApi(proxy_config=None)

                logger.info(
                    "Extracting transcript (attempt %d/%d) | video=%s | language=%s | proxy=%s",
                    attempt + 1,
                    max_retries,
                    youtube_id,
                    language,
                    "enabled" if use_proxy else "disabled"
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
                        # Tor 사용 중이면 회로 갱신
                        logger.info("Renewing Tor circuit and retrying...")
                        self._renew_tor_circuit()
                    else:
                        # 직접 연결 실패, 다음은 Tor 사용
                        logger.info(f"Direct connection blocked, will try with Tor proxy on attempt {attempt + 2}")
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
