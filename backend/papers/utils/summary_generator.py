"""
논문 요약 생성 유틸리티

OpenAI API를 사용하여 논문을 난이도별로 요약합니다.
"""

import os
import logging
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)


class SummaryGenerator:
    """논문 요약 생성기"""

    LEVEL_PROMPTS = {
        'basic': """
당신은 초보자를 위한 논문 설명가입니다.
아래 논문을 **초등학생도 이해할 수 있도록** 쉽게 요약해주세요.

요구사항:
- 전문 용어를 최소화하고, 사용할 경우 쉽게 설명
- 일상적인 비유를 사용
- 논문이 왜 중요한지, 무엇을 해결하려는지 설명
- 3-5문단으로 요약
- 한글로 작성

논문 제목: {title}
논문 요약: {summary}
""",
        'intermediate': """
당신은 중급 수준의 독자를 위한 논문 설명가입니다.
아래 논문을 **대학생 수준에서 이해할 수 있도록** 요약해주세요.

요구사항:
- 기본적인 전문 용어는 사용 가능
- 주요 방법론과 접근법 설명
- 이전 연구와의 차이점 언급
- 주요 결과와 기여도 설명
- 5-7문단으로 요약
- 한글로 작성

논문 제목: {title}
논문 요약: {summary}
""",
        'advanced': """
당신은 전문가를 위한 논문 분석가입니다.
아래 논문을 **연구자 수준에서 상세히** 분석해주세요.

요구사항:
- 전문 용어를 정확히 사용
- 방법론의 기술적 세부사항 설명
- 실험 설계 및 결과 분석
- 한계점과 향후 연구 방향
- 관련 연구와의 비교
- 7-10문단으로 상세히 요약
- 한글로 작성

논문 제목: {title}
논문 요약: {summary}
"""
    }

    def __init__(self):
        """OpenAI 클라이언트 초기화"""
        api_key = settings.OPENAI_API_KEY
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set in settings")

        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4o-mini"  # 비용 효율적인 모델

    def generate(self, title: str, summary: str, level: str) -> str:
        """
        논문 요약 생성

        Args:
            title: 논문 제목
            summary: 논문 원본 요약
            level: 난이도 (basic, intermediate, advanced)

        Returns:
            생성된 요약 텍스트

        Raises:
            ValueError: 잘못된 level 값
            Exception: API 호출 실패
        """
        if level not in self.LEVEL_PROMPTS:
            raise ValueError(f"Invalid level: {level}. Must be one of: basic, intermediate, advanced")

        prompt = self.LEVEL_PROMPTS[level].format(title=title, summary=summary)

        try:
            logger.info(f"Generating {level} summary for paper: {title[:50]}...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "당신은 논문을 이해하기 쉽게 설명하는 전문가입니다."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=2000,
                timeout=30,  # 30초 타임아웃
            )

            generated_summary = response.choices[0].message.content.strip()
            logger.info(f"Successfully generated {level} summary ({len(generated_summary)} chars)")

            return generated_summary

        except Exception as e:
            logger.error(f"Failed to generate summary: {str(e)}")
            raise Exception(f"요약 생성 중 오류가 발생했습니다: {str(e)}")


# 싱글톤 인스턴스
_generator = None


def get_generator() -> SummaryGenerator:
    """SummaryGenerator 싱글톤 인스턴스 반환"""
    global _generator
    if _generator is None:
        _generator = SummaryGenerator()
    return _generator


def generate_summary(title: str, summary: str, level: str) -> str:
    """
    편의 함수: 논문 요약 생성

    Args:
        title: 논문 제목
        summary: 논문 원본 요약
        level: 난이도 (basic, intermediate, advanced)

    Returns:
        생성된 요약 텍스트
    """
    generator = get_generator()
    return generator.generate(title, summary, level)
