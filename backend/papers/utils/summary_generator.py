"""
논문 요약 생성 유틸리티

GMS를 통한 OpenAI API를 사용하여 논문을 난이도별로 요약합니다.
"""

import logging
from config.gms_openai_client import get_gms_openai_client

logger = logging.getLogger(__name__)


class SummaryGenerator:
    """논문 요약 생성기"""

    LEVEL_PROMPTS = {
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
당신은 꼼꼼한 전공 서적 저자입니다.
아래 논문을 **학부 3-4학년 수준의 전공자가 심도 있게 학습할 수 있도록** 상세하게 요약하고 분석해주세요.

논문 제목: {title}

논문 내용:
{summary}

목표: 이 요약본만으로도 논문의 핵심 로직과 실험 결과를 충분히 학습할 수 있어야 합니다. 분량을 아끼지 말고 교과서처럼 자세히 서술하세요.

**작성 지침:**
1.  **서론 및 관련 연구**: 이 연구가 등장한 학문적 배경, 기존 SOTA(State-of-the-Art) 모델들의 한계점, 그리고 이 논문이 제시하는 독창적인 접근법(Contribution)을 상세히 서술하세요.
2.  **제안하는 방법론**: 모델 아키텍처, 알고리즘 단계, 손실 함수(Loss function) 설계 등을 수식의 의미와 함께 구체적으로 설명하세요. "왜" 이렇게 설계했는지 논리적 근거를 포함해야 합니다.
3.  **실험 및 결과**: 주요 실험 세팅, 데이터셋, 비교 모델, 그리고 결과 표(Table)가 의미하는 바를 수치와 함께 해석하세요. 단순한 나열이 아닌 "분석"을 해야 합니다.

**출력 구조 (아래 표준 형식을 기본으로 하되, 논문의 성격에 따라 유연하게 섹션을 조정해도 됩니다):**

# 1. 서론 및 연구 배경 (Introduction)
(학문적 배경, 기존 문제점, 연구의 필요성을 상세히 서술)

# 2. 제안 방법론 (Methodology)
(아키텍처 구조, 핵심 알고리즘, 수학적 직관 등을 아주 상세히 서술)

# 3. 실험 결과 및 분석 (Experiments)
(데이터셋, 실험 설정, 결과 수치 비교 및 해석)

# 4. 결론 (Conclusion)

---
**주요 용어 및 개념 정리**
- (중요 개념 1): (상세 설명)
- (중요 개념 2): (상세 설명)
- (중요 개념 3): (상세 설명)
""",
        'advanced': """
당신은 해당 분야의 수석 연구원(Principal Researcher)입니다.
아래 논문을 **동료 연구자가 완벽하게 재구성(Re-implementation)하거나 후속 연구를 진행할 수 있을 정도로** 완벽하게 분해하고 재구성하세요.

논문 제목: {title}

논문 내용:
{summary}

목표: 논문의 모든 디테일(수식, 파라미터, 아키텍처, 실험적 통찰 등)을 빠짐없이 기록하여, 이 글만 보고도 논문의 내용을 90% 이상 복원할 수 있어야 합니다.

**작성 지침:**
1.  **Executive Summary & Contributions**: 저자가 주장하는 핵심 기여(Contribution)를 명확히 정의하고, 이 연구가 분야 내에서 차지하는 위치를 비판적으로 분석하세요.
2.  **Detailed Methodology / Theoretical Analysis**:
    *   System/Model Architecture: 레이어 구성, 연결 방식, 입출력 차원 등 상세 분석. (이론 논문인 경우 증명 과정 및 정리 서술)
    *   Key Algorithms / Proofs: 핵심 메커니즘의 수학적 유도 과정 및 직관.
    *   Objective Functions / Constraints: 학습 목표, 최적화 전략 또는 시스템 제약 사항.
3.  **Experimental Analysis / Case Studies**:
    *   Baselines vs Proposed: 성능 격차의 원인 분석.
    *   Ablation Studies: 각 모듈의 기여도 분석.
    *   Qualitative Results: 시각화 결과나 예시 분석. (HCI 논문인 경우 사용자 스터디 결과 및 통계적 유의성 분석)
4.  **Discussion & Future Work**: 이 모델/이론의 한계점(Limitations), 실패 케이스(Failure modes), 그리고 발전 가능한 방향성 제시.

**출력 구조 (논문의 유형-Theoretical, Survey, Experimental 등-에 따라 아래 섹션을 적절히 변경하거나 통합하여 최적의 구조로 작성하세요):**

# 1. Executive Summary & Contributions
(연구의 핵심 요약 및 기여점 상세 나열)

# 2. Detailed Methodology (or Theoretical Analysis)
(수식, 아키텍처, 증명, 알고리즘 등을 논문 성격에 맞게 매우 상세하게 기술)

# 3. Experimental Analysis (or Case Studies / Proofs)
(실험 결과, 비교 분석, 사용자 스터디, 혹은 주요 정리의 증명)

# 4. Critical Discussion & Limitations
(모델/이론의 한계, 잠재적 문제점, 비판적 시각)

# 5. Future Research Directions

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
        self.model = "gpt-5-mini"  # GPT-5 Mini 모델

    def generate(self, title: str, summary: str, level: str, full_text: str = None) -> str:
        """
        논문 요약 생성
        """
        if level not in self.LEVEL_PROMPTS:
            raise ValueError(f"Invalid level: {level}. Must be one of: basic, intermediate, advanced")

        # full_text가 제공되면 사용, 아니면 abstract 사용
        content = full_text if full_text else summary
        logger.info(f"[Summary Debug] Input type: {'Full Text' if full_text else 'Abstract'}")
        logger.info(f"[Summary Debug] Content length before truncation: {len(content)}")

        # full_text가 너무 길면 잘라내기 (토큰 제한 고려)
        # GPT-5-mini는 400k 컨텍스트를 지원하므로 입력 길이를 대폭 늘림
        max_chars = 1000000  # 약 250000~300000 토큰 (출력 토큰 고려하여 여유있게 설정)
        if len(content) > max_chars:
            logger.warning(f"Content too long ({len(content)} chars), truncating to {max_chars}")
            content = content[:max_chars] + "\n\n[나머지 내용 생략...]"

        prompt = self.LEVEL_PROMPTS[level].format(title=title, summary=content)

        try:
            logger.info(f"Generating {level} summary for paper: {title[:50]}...")

            messages = [
                {
                    "role": "system",
                    "content": "당신은 논문을 아주 상세하고 깊이 있게 분석하는 전문가입니다. 절대 내용을 축약하지 말고, 최대한 자세하고 길게 설명하세요."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ]

            generated_summary = self.client.chat_completion(
                messages=messages,
                model=self.model,
                temperature=1.0,  # gpt-5-mini는 temperature=1만 지원
                max_tokens=50000,  # GPT-5-mini의 큰 컨텍스트 활용하여 더 상세한 출력 (10000 -> 50000)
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
