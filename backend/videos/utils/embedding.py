"""
임베딩 생성 유틸리티

GMS를 사용하여 텍스트 임베딩을 생성합니다.
"""

import logging
import requests
from django.conf import settings

logger = logging.getLogger(__name__)


class EmbeddingGenerator:
    """GMS 기반 임베딩 생성기"""

    def __init__(self):
        self.api_key = settings.GMS_KEY
        self.api_url = getattr(settings, 'GMS_URL', "https://gms.ssafy.io/gmsapi/api.openai.com/v1/embeddings")
        self.model = "text-embedding-3-small"

    def generate(self, text: str) -> list[float]:
        """
        텍스트 임베딩 생성

        Args:
            text: 임베딩할 텍스트

        Returns:
            임베딩 벡터 (list of floats)

        Raises:
            Exception: API 호출 실패
        """
        # 텍스트 길이 제한 (토큰 제한 방지, 약 8191 토큰 한도)
        max_length = 8000
        if len(text) > max_length:
            logger.warning(f"Text too long for embedding ({len(text)} chars), truncating to {max_length}")
            text = text[:max_length]

        try:
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            data = {
                "input": text,
                "model": self.model
            }

            response = requests.post(self.api_url, headers=headers, json=data, timeout=10)

            if response.status_code != 200:
                logger.error(f"GMS Embedding API Error: {response.text}")
                raise Exception(f"GMS API Error: {response.status_code} - {response.text}")

            return response.json()['data'][0]['embedding']

        except Exception as e:
            logger.error(f"Failed to generate embedding: {str(e)}")
            raise


# 싱글톤 인스턴스 및 편의 함수
_generator = None

def generate_embedding(text: str) -> list[float]:
    global _generator
    if _generator is None:
        _generator = EmbeddingGenerator()
    return _generator.generate(text)