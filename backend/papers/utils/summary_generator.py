"""
논문 요약 생성 유틸리티

GMS를 통한 OpenAI API를 사용하여 논문을 난이도별로 요약합니다.
"""

import logging
import os
from config.gms_openai_client import get_gms_openai_client

logger = logging.getLogger(__name__)


class SummaryGenerator:
    """논문 요약 생성기"""

    LEVEL_PROMPTS_OLD = {
        'basic': """
당신은 친절하고 자세한 논문 해설가입니다.
아래 논문을 **전공자가 아닌 일반인도 깊이 있게 이해할 수 있도록** 아주 상세하게 설명해주세요.

논문 제목: {title}

논문 내용:
{summary}

목표: 독자가 이 논문을 읽지 않고도 논문의 전체 맥락, 문제 의식, 해결 방법, 그리고 그 의미를 완벽하게 파악할 수 있어야 합니다. 절대 짧게 줄이지 마세요.

**작성 지침:**
1.  **배경 설명**: 이 연구가 왜 필요한지, 기존에는 어떤 문제가 있었는지, 아주 구체적인 예시와 비유를 들어 설명하세요. (1000자 이상)
2.  **핵심 아이디어**: 이 논문이 제안하는 해결책이 무엇인지, "어떻게" 작동하는지 단계별로 풀어서 설명하세요. 전문 용어는 반드시 풀어서 설명해야 합니다. (1500자 이상)
3.  **결과 및 의의**: 이 연구가 가져온 변화가 무엇인지, 앞으로 세상을 어떻게 바꿀지 설명하세요. (500자 이상)

**출력 구조 (아래 표준 형식을 기본으로 하되, 논문의 성격에 따라 유연하게 섹션을 조정해도 됩니다):**

# 1. 연구 배경 및 필요성
(여기에 배경 설명을 구체적인 사례와 함께 아주 길고 자세하게 작성하세요.)

# 2. 핵심 해결 방법 (How it works)
(여기에 핵심 기술이나 아이디어를 비유와 심층적인 설명을 곁들여 단계별로 작성하세요.)

# 3. 연구의 파급 효과 및 결론
(여기에 연구 결과의 의미와 미래 전망을 작성하세요.)

---
**주요 용어 정리**
- (논문에 등장하는 중요 용어 1): (쉬운 설명)
- (논문에 등장하는 중요 용어 2): (쉬운 설명)
- (논문에 등장하는 중요 용어 3): (쉬운 설명)
""",
        'intermediate': """
당신은 CS 연구를 **학부 3-4학년 수준의 학생**이 이해할 수 있도록 심도 있게 요약하는 연구자입니다. 아래 논문을 **학부생이 충분히 이해할 수 있을 정도로** 상세히 요약해주세요.

논문 제목: {title}

논문 내용:
{summary}

목표: 이 요약만으로 논문의 핵심 아이디어와 실험 결과를 충분히 이해할 수 있도록 설명해주세요.

**작성 가이드라인:**
1.  **서론 및 관련 연구 (800자 이상)**: 기존 연구의 한계점과 이 논문이 제시하는 기여점을 명확히 설명하세요.
2.  **제안된 방법론 (1000자 이상)**: 논문에서 제안한 알고리즘, 모델 구조, 또는 핵심 아이디어를 자세히 설명해주세요. 수학적 기법이 있다면 직관적으로 이해할 수 있도록 설명해주세요.
3.  **실험 및 결과 (800자 이상)**: 실험 설정, 데이터셋, 비교 모델과 결과를 간단히 요약하고, 그 의미를 해석해주세요.

**출력 구조 (아래 표준 형식을 기본으로 하되, 논문의 성격에 따라 유연하게 섹션을 조정해도 됩니다):**

# 1. 서론 및 관련 연구
(연구 배경 및 기여점 요약)

# 2. 제안된 방법론
(핵심 아이디어 및 알고리즘 설명)

# 3. 실험 결과 및 해석
(실험 설정 및 결과 분석)

# 4. 결론

---
**주요 용어 및 개념 정리**
- (중요 개념 1): (상세 설명)
- (중요 개념 2): (상세 설명)
- (중요 개념 3): (상세 설명)
""",
        'advanced': """
당신은 컴퓨터 과학(CS) 분야의 수석 연구원입니다. 아래 논문을 **동료 연구자가 후속 연구나 재구성(Re-implementation)을 할 수 있을 정도로** 완벽하게 분석해주세요.

논문 제목: {title}

논문 내용:
{summary}

목표: 논문의 모든 세부 사항(이론, 알고리즘, 수식, 실험 등)을 빠짐없이 기록하여, 이 설명만 보고도 논문의 내용을 거의 복원할 수 있도록 해주세요.

**작성 가이드라인:**
1. **Abstract & Contributions (500자 이상)**: 연구의 핵심 기여와 이 연구가 CS 분야 내에서 차지하는 위치를 명확히 정의하세요. (알고리즘, 시스템, 이론 등 해당 분야에 맞는 기여를 분석)
2. **방법론 분석 (1500자 이상)**:
   * **이론적 기법**: 연구에서 사용된 알고리즘, 수학적 모델, 이론적 근거를 깊이 있게 분석하고 설명하세요.
   * **시스템 설계**: 시스템 기반 연구라면, 시스템 아키텍처와 구성 요소의 설계 원리를 상세히 설명하세요.
   * **데이터 구조/알고리즘**: 논문이 다룬 알고리즘이나 데이터 구조의 핵심 설계 원리를 깊이 있게 분석하세요.
3. **실험 및 분석 (1500자 이상)**: 실험 설계, 사용된 데이터셋, 비교 모델, 성능 분석 등을 상세히 설명하고, 실험 결과를 명확히 해석하세요. (실험이 중요한 경우, 모델과 알고리즘을 비교하며 분석)
4. **한계점 및 향후 연구 (500자 이상)**: 연구의 한계점, 모델의 제한 사항, 실패 사례 등을 분석하고, 향후 연구가 나아갈 방향을 제시하세요.

**출력 구조 (논문의 유형-Theoretical, Survey, Experimental 등-에 따라 아래 섹션을 적절히 변경하거나 통합하여 최적의 구조로 작성하세요):**

# 1. 핵심 기여 및 개요
(연구의 기여와 해당 분야에서의 위치 분석)

# 2. 방법론 분석
(이론적 기법, 알고리즘, 시스템 설계 등 분석)

# 3. 실험 분석
(실험 설계, 데이터셋, 결과 분석)

# 4. 한계점 및 향후 연구
(모델/시스템의 한계점, 발전 방향)

---
**핵심 개념 및 용어 (Key Concepts)**
- (핵심 개념 1): (수식 및 심층 설명)
- (핵심 개념 2): (수식 및 심층 설명)
- (핵심 개념 3): (수식 및 심층 설명)
"""
    }

    def __init__(self):
        """GMS OpenAI 클라이언트 초기화"""
        self.client = get_gms_openai_client()
        self.model = "gpt-5-nano"  # GPT-5 Nano 모델
        self.prompts_dir = os.path.join(os.path.dirname(__file__), '..', '..', 'prompts', 'papers')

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

    def generate(self, title: str, summary: str, level: str, full_text: str = None) -> str:
        """
        논문 요약 생성
        """
        valid_levels = ['basic', 'intermediate', 'advanced']
        if level not in valid_levels:
            raise ValueError(f"Invalid level: {level}. Must be one of: {', '.join(valid_levels)}")

        # full_text가 제공되면 사용, 아니면 abstract 사용
        content = full_text if full_text else summary
        logger.info(f"[Summary Debug] Input type: {'Full Text' if full_text else 'Abstract'}")
        logger.info(f"[Summary Debug] Content length before truncation: {len(content)}")

        # full_text가 너무 길면 잘라내기 (토큰 제한 고려)
        # GPT-5-nano 모델 사용
        max_chars = 1000000  # 약 250000~300000 토큰 (출력 토큰 고려하여 여유있게 설정)
        if len(content) > max_chars:
            logger.warning(f"Content too long ({len(content)} chars), truncating to {max_chars}")
            content = content[:max_chars] + "\n\n[나머지 내용 생략...]"

        # Markdown 파일에서 프롬프트 로드
        prompt_template = self._load_prompt(level)
        prompt = prompt_template.format(title=title, summary=content)

        try:
            logger.info(f"Generating {level} summary for paper: {title[:50]}...")

            messages = [
                {
                    "role": "system",
                    "content": "당신은 논문을 아주 상세하고 깊이 있게 분석하는 전문가입니다. 절대 내용을 축약하지 말고, 최대한 자세하게 설명하세요."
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
                max_tokens=50000,  # GPT-5-nano의 큰 컨텍스트 활용하여 더 상세한 출력 (10000 -> 50000)
                timeout=180  # 긴 생성을 위해 타임아웃 연장
            )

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


def generate_summary(title: str, summary: str, level: str, full_text: str = None) -> str:
    """
    편의 함수: 논문 요약 생성

    Args:
        title: 논문 제목
        summary: 논문 원본 요약 (abstract)
        level: 난이도 (basic, intermediate, advanced)
        full_text: 논문 전문 (선택사항)

    Returns:
        생성된 요약 텍스트
    """
    generator = get_generator()
    return generator.generate(title, summary, level, full_text)
