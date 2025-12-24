"""
GMS 기반 OpenAI API 클라이언트

SSAFY GMS 게이트웨이를 통해 OpenAI API를 호출하는 공통 유틸리티입니다.
모든 OpenAI API 호출은 이 클라이언트를 통해 이루어집니다.
"""

import logging
import requests
from django.conf import settings
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


class GMSOpenAIClient:
    """GMS를 통한 OpenAI API 클라이언트"""

    # SSAFY GMS 게이트웨이 URL
    BASE_URL = "https://gms.ssafy.io/gmsapi/api.openai.com/v1"
    CHAT_COMPLETIONS_URL = f"{BASE_URL}/chat/completions"
    EMBEDDINGS_URL = f"{BASE_URL}/embeddings"

    def __init__(self):
        """GMS 클라이언트 초기화"""
        self.api_key = settings.GMS_KEY
        if not self.api_key:
            raise ValueError("GMS_KEY is not set in settings")

        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = "gpt-5-mini",
        temperature: float = 0.7,
        max_tokens: int = 50000,
        timeout: int = 180
    ) -> str:
        """
        Chat Completions API 호출

        Args:
            messages: 대화 메시지 리스트
            model: 사용할 모델 (기본: gpt-5-mini, 400k 컨텍스트)
            temperature: 창의성 수준 (0.0 ~ 2.0)
            max_tokens: 최대 출력 토큰 수 (기본: 50000)
            timeout: 타임아웃 (초)

        Returns:
            생성된 텍스트

        Raises:
            Exception: API 호출 실패 시
        """
        payload = {
            "model": model,
            "messages": messages,
            "max_completion_tokens": max_tokens  # gpt-5 모델은 max_completion_tokens 사용
        }

        # gpt-5 모델은 temperature=1만 지원하므로 1이 아닌 경우에만 포함
        # (기본값이 1이므로 생략 가능)
        if temperature != 1.0:
            logger.warning(f"gpt-5 모델은 temperature=1만 지원합니다. 요청값 {temperature}은 무시됩니다.")
        # temperature 파라미터를 아예 보내지 않음 (기본값 1 사용)

        try:
            logger.info(f"Calling GMS OpenAI Chat API (model={model})")

            response = requests.post(
                self.CHAT_COMPLETIONS_URL,
                json=payload,
                headers=self.headers,
                timeout=timeout
            )

            response.raise_for_status()

            result = response.json()
            content = result["choices"][0]["message"]["content"].strip()

            logger.info(f"Successfully received response ({len(content)} chars)")
            return content

        except requests.exceptions.RequestException as e:
            error_detail = ""
            if hasattr(e, 'response') and e.response is not None:
                error_detail = f" Response: {e.response.text}"
            logger.error(f"GMS OpenAI API request failed: {str(e)}{error_detail}")
            raise Exception(f"OpenAI API 호출 중 오류가 발생했습니다: {str(e)}{error_detail}")
        except (KeyError, IndexError) as e:
            logger.error(f"Failed to parse API response: {str(e)}")
            raise Exception(f"API 응답 파싱 중 오류가 발생했습니다: {str(e)}")

    def create_embedding(
        self,
        text: str,
        model: str = "text-embedding-3-small",
        max_length: int = 2000
    ) -> List[float]:
        """
        Embeddings API 호출

        Args:
            text: 임베딩으로 변환할 텍스트
            model: 사용할 임베딩 모델 (기본: text-embedding-3-small)
            max_length: 텍스트 최대 길이 (토큰 제한)

        Returns:
            임베딩 벡터 (1536차원 리스트)

        Raises:
            Exception: API 호출 실패 시
        """
        # 텍스트 길이 제한
        truncated_text = text.strip()[:max_length]

        payload = {
            "model": model,
            "input": truncated_text
        }

        try:
            logger.info(f"Calling GMS OpenAI Embeddings API (model={model})")

            response = requests.post(
                self.EMBEDDINGS_URL,
                json=payload,
                headers=self.headers,
                timeout=30
            )

            response.raise_for_status()

            result = response.json()
            embedding = result["data"][0]["embedding"]

            logger.info(f"Successfully generated embedding ({len(embedding)} dimensions)")
            return embedding

        except requests.exceptions.RequestException as e:
            logger.error(f"GMS OpenAI API request failed: {str(e)}")
            raise Exception(f"임베딩 생성 중 오류가 발생했습니다: {str(e)}")
        except (KeyError, IndexError) as e:
            logger.error(f"Failed to parse API response: {str(e)}")
            raise Exception(f"API 응답 파싱 중 오류가 발생했습니다: {str(e)}")


# 싱글톤 인스턴스
_client = None


def get_gms_openai_client() -> GMSOpenAIClient:
    """GMSOpenAIClient 싱글톤 인스턴스 반환"""
    global _client
    if _client is None:
        _client = GMSOpenAIClient()
    return _client
