"""
문서 요약 생성 유틸리티

GMS를 통한 OpenAI API를 사용하여 PDF 문서를 난이도별로 요약합니다.
"""

import logging
import os
from config.gms_openai_client import get_gms_openai_client

logger = logging.getLogger(__name__)


class DocumentSummaryGenerator:
    """문서 요약 생성기"""

    LEVEL_PROMPTS_OLD = {
        'basic': """
당신은 초보자를 위한 문서 설명가입니다.
아래 문서의 내용을 **초등학생도 이해할 수 있도록** 쉽게 요약해주세요.

요구사항:
- 전문 용어를 최소화하고, 사용할 경우 쉽게 설명
- 일상적인 비유를 사용
- 문서가 무엇을 설명하는지, 왜 중요한지 설명
- 주요 내용을 3-5개의 핵심 포인트로 정리
- 한글로 작성

문서 제목: {title}
문서 내용: {text}
""",
        'intermediate': """
당신은 중급 수준의 학습자를 위한 문서 분석가입니다.
아래 문서의 내용을 **대학생 수준에서 이해할 수 있도록** 요약해주세요.

요구사항:
- 기본적인 전문 용어는 사용 가능
- 주요 개념과 설명 방법 정리
- 실용적인 예시나 응용 사례 언급
- 핵심 내용을 5-7개의 섹션으로 구조화
- 한글로 작성

문서 제목: {title}
문서 내용: {text}
""",
        'advanced': """
당신은 전문가를 위한 문서 분석가입니다.
아래 문서의 내용을 **전문가 수준에서 상세히** 분석해주세요.

요구사항:
- 전문 용어를 정확히 사용
- 기술적 세부사항과 구현 방법 설명
- 장단점 및 한계점 분석
- 관련 기술이나 방법론과의 비교
- 실무 적용 시 고려사항
- 7-10개의 섹션으로 상세히 구조화
- 한글로 작성

문서 제목: {title}
문서 내용: {text}
"""
    }

    def __init__(self):
        """GMS OpenAI 클라이언트 초기화"""
        self.client = get_gms_openai_client()
        self.model = "gpt-5-nano"  # GPT-5 Nano 모델
        self.prompts_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'prompts', 'documents')

    def _load_prompt(self, level: str) -> str:
        """
        프롬프트 파일 로드

        Args:
            level: 난이도 (basic, intermediate, advanced)

        Returns:
            프롬프트 템플릿 문자열
        """
        prompt_file = os.path.join(self.prompts_dir, f"{level}.md")
        try:
            with open(prompt_file, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"Prompt file not found: {prompt_file}")
            raise ValueError(f"Prompt file for level '{level}' not found")
        except Exception as e:
            logger.error(f"Failed to load prompt file: {str(e)}")
            raise Exception(f"프롬프트 파일 로드 중 오류가 발생했습니다: {str(e)}")

    def generate(self, title: str, text: str, level: str) -> str:
        """
        문서 요약 생성

        Args:
            title: 문서 제목
            text: 문서 텍스트 전문
            level: 난이도 (basic, intermediate, advanced)

        Returns:
            생성된 요약 텍스트

        Raises:
            ValueError: 잘못된 level 값
            Exception: API 호출 실패
        """
        valid_levels = ['basic', 'intermediate', 'advanced']
        if level not in valid_levels:
            raise ValueError(f"Invalid level: {level}. Must be one of: {', '.join(valid_levels)}")

        # 텍스트가 너무 길면 앞부분만 사용 (GMS API 요청 크기 제한)
        # GPT-5-nano는 400k 토큰 컨텍스트를 지원하지만 HTTP 프록시 제한이 있음
        max_text_length = 100000  # 약 25000 토큰 (GMS HTTP 프록시 제한 고려)
        if len(text) > max_text_length:
            logger.warning(f"Text too long ({len(text)} chars), truncating to {max_text_length}")
            text = text[:max_text_length] + "\n\n... [문서가 너무 길어 일부만 표시됩니다]"

        # Markdown 파일에서 프롬프트 로드
        prompt_template = self._load_prompt(level)
        prompt = prompt_template.format(title=title, text=text)

        try:
            logger.info(f"Generating {level} summary for document: {title[:50]}...")

            messages = [
                {
                    "role": "system",
                    "content": "당신은 문서 내용을 이해하기 쉽게 설명하는 전문가입니다."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            generated_summary = self.client.chat_completion(
                messages=messages,
                model=self.model,
                temperature=1.0,  # gpt-5 모델은 temperature=1만 지원
                max_tokens=30000,  # GPT-5-nano의 큰 컨텍스트 활용
                timeout=120
            )

            logger.info(f"Successfully generated {level} summary ({len(generated_summary)} chars)")

            return generated_summary

        except Exception as e:
            logger.error(f"Failed to generate summary: {str(e)}")
            raise Exception(f"요약 생성 중 오류가 발생했습니다: {str(e)}")


# 싱글톤 인스턴스
_generator = None


def get_generator() -> DocumentSummaryGenerator:
    """DocumentSummaryGenerator 싱글톤 인스턴스 반환"""
    global _generator
    if _generator is None:
        _generator = DocumentSummaryGenerator()
    return _generator


def generate_summary(title: str, text: str, level: str) -> str:
    """
    편의 함수: 문서 요약 생성

    Args:
        title: 문서 제목
        text: 문서 텍스트
        level: 난이도 (basic, intermediate, advanced)

    Returns:
        생성된 요약 텍스트
    """
    generator = get_generator()
    return generator.generate(title, text, level)
