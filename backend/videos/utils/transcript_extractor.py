"""
YouTube 자막 추출 유틸리티
youtube-transcript-api 1.2.3 버전 기준

Webshare residential proxy 사용
"""

import logging
import os
import time
import random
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

# Webshare API URL (환경변수에서 가져오거나 기본값 사용)
WEBSHARE_API_URL = os.getenv(
    "WEBSHARE_PROXY_LIST_URL",
    "https://proxy.webshare.io/api/v2/proxy/list/download/suznebgayaclwpxorcxstvbzlzusatvrepwhqwlk/-/any/sourceip/ip/-/?plan_id=12483355"
)

# Fallback: 하드코딩된 프록시 리스트 (API 실패 시 사용, IP whitelist)
FALLBACK_PROXIES = [
    "http://142.111.48.253:7030",
    "http://31.59.20.176:6754",
    "http://23.95.150.145:6114",
    "http://198.23.239.134:6540",
    "http://107.172.163.27:6543",
    "http://198.105.121.200:6462",
    "http://64.137.96.74:6641",
    "http://84.247.60.125:6095",
    "http://216.10.27.159:6837",
    "http://142.111.67.146:5611",
]


def _load_proxies_from_webshare():
    """
    Webshare API에서 프록시 리스트 다운로드

    IP whitelist 방식이므로 인증 불필요

    Returns:
        list: 프록시 URL 리스트 (형식: http://host:port)
    """
    try:
        logger.info(f"Fetching proxy list from Webshare API: {WEBSHARE_API_URL}")
        response = requests.get(WEBSHARE_API_URL, timeout=10)
        response.raise_for_status()

        logger.info(f"Webshare API response status: {response.status_code}")
        logger.info(f"Webshare API response length: {len(response.text)} chars")

        # 응답 파싱 (형식: host:port)
        proxies = []
        raw_lines = response.text.strip().split('\n')
        logger.info(f"Raw response lines count: {len(raw_lines)}")

        for idx, line in enumerate(raw_lines):
            line = line.strip()
            if not line:
                continue

            # host:port 형식 파싱
            parts = line.split(':')
            if len(parts) == 2:
                host, port = parts

                # 포트 번호 검증 (1-65535)
                try:
                    port_num = int(port)
                    if not (1 <= port_num <= 65535):
                        logger.warning(f"Invalid port number on line {idx+1}: {port} (must be 1-65535)")
                        continue
                except ValueError:
                    logger.warning(f"Invalid port format on line {idx+1}: {port}")
                    continue

                proxy_url = f"http://{host}:{port}"
                proxies.append(proxy_url)
                logger.debug(f"Parsed proxy #{idx+1}: {proxy_url}")
            else:
                logger.warning(f"Invalid proxy format on line {idx+1}: {line}")

        if proxies:
            logger.info(f"Successfully loaded {len(proxies)} proxies from Webshare API")
            logger.info(f"First 3 proxies: {proxies[:3]}")
            return proxies
        else:
            logger.warning("No proxies found in Webshare API response")
            logger.warning(f"Raw response preview: {response.text[:200]}")
            return FALLBACK_PROXIES

    except Exception as e:
        logger.warning(f"Failed to load proxies from Webshare API: {e}")
        logger.info(f"Using fallback proxy list ({len(FALLBACK_PROXIES)} proxies)")
        return FALLBACK_PROXIES


class TranscriptExtractor:
    """YouTube 자막 추출기"""

    def __init__(self):
        # Webshare API에서 프록시 리스트 로드
        proxy_list = _load_proxies_from_webshare()
        self.proxy_pool = proxy_list.copy()
        random.shuffle(self.proxy_pool)  # 프록시 순서를 무작위로 섞음
        self.proxy_index = 0

        logger.info(f"Initialized with {len(self.proxy_pool)} Webshare residential proxies")

        # 초기에는 프록시 없이 시작 (서버 IP 먼저 시도)
        self.ytt_api = YouTubeTranscriptApi(proxy_config=None)
        self._using_proxy = False

    def _get_next_proxy(self):
        """프록시 풀에서 다음 프록시 가져오기 (순환)"""
        if not self.proxy_pool:
            logger.warning("No proxies available in pool")
            return None

        proxy_url = self.proxy_pool[self.proxy_index]
        self.proxy_index = (self.proxy_index + 1) % len(self.proxy_pool)

        # 프록시 정보 로깅 (IP whitelist 방식이므로 인증정보 없음)
        logger.info(f"Using proxy {self.proxy_index}/{len(self.proxy_pool)}: {proxy_url}")

        return proxy_url

    def extract(self, youtube_id: str, language: str = "en", max_retries: int = 12):
        """
        YouTube 비디오 자막 추출 (Webshare residential proxy 로테이션)

        전략:
        - 처음 2번: 서버 IP로 직접 시도 (프록시 없이)
        - 3번째부터: Webshare residential proxy 사용 (매 시도마다 다른 IP)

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
                if use_proxy:
                    # 매 시도마다 다른 residential proxy 사용
                    proxy_url = self._get_next_proxy()
                    if proxy_url:
                        proxy_config = GenericProxyConfig(
                            http_url=proxy_url,
                            https_url=proxy_url,
                        )
                        self.ytt_api = YouTubeTranscriptApi(proxy_config=proxy_config)
                        self._using_proxy = True
                    else:
                        logger.warning("No proxy available, falling back to direct connection")
                        self.ytt_api = YouTubeTranscriptApi(proxy_config=None)
                        self._using_proxy = False
                elif self._using_proxy:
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
                    "residential_proxy" if use_proxy else "direct"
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
                        # Residential proxy 사용 중 - 다음 IP로 변경
                        logger.info("Rotating to next residential proxy IP...")
                        time.sleep(1)  # 짧은 대기
                    else:
                        # 직접 연결 실패, 다음은 residential proxy 사용
                        logger.info(f"Direct connection blocked, will try with residential proxy on attempt {attempt + 2}")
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
