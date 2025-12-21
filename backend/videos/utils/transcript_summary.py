"""
자막 요약 생성 유틸리티

OpenAI API를 사용하여 YouTube 자막을 난이도별로 요약합니다.
"""

import logging
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger(__name__)


class TranscriptSummaryGenerator:
    """자막 요약 생성기"""

    LEVEL_PROMPTS = {
        'basic': """
당신은 초보자를 위한 YouTube 영상 설명가입니다.
아래 영상의 자막을 **초등학생도 이해할 수 있도록** 쉽게 요약해주세요.

요구사항:
- 전문 용어를 최소화하고, 사용할 경우 쉽게 설명
- 일상적인 비유를 사용
- 영상이 무엇을 설명하는지, 왜 중요한지 설명
- 주요 내용을 3-5개의 핵심 포인트로 정리
- 한글로 작성

영상 제목: {title}
자막 내용: {transcript}
""",
        'intermediate': """
당신은 중급 수준의 학습자를 위한 YouTube 영상 분석가입니다.
아래 영상의 자막을 **대학생 수준에서 이해할 수 있도록** 요약해주세요.

요구사항:
- 기본적인 전문 용어는 사용 가능
- 주요 개념과 설명 방법 정리
- 실용적인 예시나 응용 사례 언급
- 핵심 내용을 5-7개의 섹션으로 구조화
- 한글로 작성

영상 제목: {title}
자막 내용: {transcript}
""",
        'advanced': """
당신은 전문가를 위한 YouTube 영상 분석가입니다.
아래 영상의 자막을 **전문가 수준에서 상세히** 분석해주세요.

요구사항:
- 전문 용어를 정확히 사용
- 기술적 세부사항과 구현 방법 설명
- 장단점 및 한계점 분석
- 관련 기술이나 방법론과의 비교
- 실무 적용 시 고려사항
- 7-10개의 섹션으로 상세히 구조화
- 한글로 작성

영상 제목: {title}
자막 내용: {transcript}
"""
    }

    def __init__(self):
        """OpenAI 클라이언트 초기화"""
        api_key = settings.OPENAI_API_KEY
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set in settings")

        self.client = OpenAI(api_key=api_key)
        self.model = "gpt-4o-mini"  # 비용 효율적인 모델

    def generate(self, title: str, transcript: str, level: str) -> str:
        """
        자막 요약 생성

        Args:
            title: 영상 제목
            transcript: 영상 자막 전문
            level: 난이도 (basic, intermediate, advanced)

        Returns:
            생성된 요약 텍스트

        Raises:
            ValueError: 잘못된 level 값
            Exception: API 호출 실패
        """
        if level not in self.LEVEL_PROMPTS:
            raise ValueError(f"Invalid level: {level}. Must be one of: basic, intermediate, advanced")

        # 자막이 너무 길면 앞부분만 사용 (GPT 토큰 제한)
        max_transcript_length = 8000  # 약 2000 토큰
        if len(transcript) > max_transcript_length:
            logger.warning(f"Transcript too long ({len(transcript)} chars), truncating to {max_transcript_length}")
            transcript = transcript[:max_transcript_length] + "... [자막이 너무 길어 일부만 표시됩니다]"

        prompt = self.LEVEL_PROMPTS[level].format(title=title, transcript=transcript)

        try:
            logger.info(f"Generating {level} summary for video: {title[:50]}...")

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "당신은 YouTube 영상 내용을 이해하기 쉽게 설명하는 전문가입니다."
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


def get_generator() -> TranscriptSummaryGenerator:
    """TranscriptSummaryGenerator 싱글톤 인스턴스 반환"""
    global _generator
    if _generator is None:
        _generator = TranscriptSummaryGenerator()
    return _generator


def generate_summary(title: str, transcript: str, level: str) -> str:
    """
    편의 함수: 자막 요약 생성

    Args:
        title: 영상 제목
        transcript: 영상 자막 전문
        level: 난이도 (basic, intermediate, advanced)

    Returns:
        생성된 요약 텍스트
    """
    generator = get_generator()
    return generator.generate(title, transcript, level)
