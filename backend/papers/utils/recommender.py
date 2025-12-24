"""
코사인 유사도 기반 논문 추천 시스템

pgvector의 코사인 거리(<=>)를 활용하여 유사한 논문을 추천합니다.
"""
import logging
from django.db.models import F
from pgvector.django import CosineDistance

logger = logging.getLogger(__name__)


class PaperRecommender:
    """논문 추천 엔진"""

    def __init__(self):
        """추천 엔진 초기화"""
        pass

    def get_similar_papers(self, paper, limit=10, exclude_self=True):
        """
        코사인 유사도 기반 유사 논문 추천

        Args:
            paper: 기준이 되는 Paper 객체
            limit (int): 반환할 논문 개수 (기본값: 10)
            exclude_self (bool): 자기 자신 제외 여부 (기본값: True)

        Returns:
            QuerySet: 유사도 순으로 정렬된 논문 목록
                      각 논문에 'similarity_score' 속성 추가

        Raises:
            ValueError: 기준 논문에 임베딩이 없는 경우
        """
        if paper.embedding is None:
            raise ValueError(f"논문 '{paper.title}'에 임베딩이 없습니다. 먼저 임베딩을 생성해주세요.")

        # Paper 모델 임포트 (순환 참조 방지)
        from papers.models import Paper

        # pgvector의 코사인 거리 계산
        # 코사인 거리 = 1 - 코사인 유사도
        # 거리가 작을수록 유사함
        queryset = Paper.objects.filter(
            embedding__isnull=False  # 임베딩이 있는 논문만
        ).annotate(
            # 코사인 거리 계산 및 저장
            distance=CosineDistance('embedding', paper.embedding)
        ).order_by('distance')  # 거리가 가까운 순

        # 자기 자신 제외
        if exclude_self:
            queryset = queryset.exclude(id=paper.id)

        # 제한된 개수만 반환
        queryset = queryset[:limit]

        # 유사도 스코어 추가 (코사인 유사도 = 1 - 코사인 거리)
        # 유사도는 0~1 범위, 1에 가까울수록 유사
        papers_with_score = []
        for p in queryset:
            p.similarity_score = 1 - p.distance
            papers_with_score.append(p)

        logger.info(
            f"Found {len(papers_with_score)} similar papers for '{paper.title[:50]}...'"
        )

        return papers_with_score

    def get_similar_papers_by_category(self, paper, limit=10, exclude_self=True):
        """
        동일 카테고리 내에서 유사 논문 추천

        Args:
            paper: 기준이 되는 Paper 객체
            limit (int): 반환할 논문 개수
            exclude_self (bool): 자기 자신 제외 여부

        Returns:
            QuerySet: 동일 카테고리 내 유사 논문 목록
        """
        if paper.embedding is None:
            raise ValueError(f"논문 '{paper.title}'에 임베딩이 없습니다.")

        from papers.models import Paper

        queryset = Paper.objects.filter(
            embedding__isnull=False,
            category=paper.category  # 동일 카테고리만
        ).annotate(
            distance=CosineDistance('embedding', paper.embedding)
        ).order_by('distance')

        if exclude_self:
            queryset = queryset.exclude(id=paper.id)

        queryset = queryset[:limit]

        papers_with_score = []
        for p in queryset:
            p.similarity_score = 1 - p.distance
            papers_with_score.append(p)

        logger.info(
            f"Found {len(papers_with_score)} similar papers in category "
            f"'{paper.category.name}' for '{paper.title[:50]}...'"
        )

        return papers_with_score

    def get_similar_papers_by_topics(self, paper, limit=10, exclude_self=True):
        """
        공통 토픽을 가진 유사 논문 추천

        Args:
            paper: 기준이 되는 Paper 객체
            limit (int): 반환할 논문 개수
            exclude_self (bool): 자기 자신 제외 여부

        Returns:
            QuerySet: 공통 토픽을 가진 유사 논문 목록
        """
        if paper.embedding is None:
            raise ValueError(f"논문 '{paper.title}'에 임베딩이 없습니다.")

        from papers.models import Paper

        # 기준 논문의 토픽들
        paper_topics = paper.topics.all()

        if not paper_topics.exists():
            # 토픽이 없으면 일반 유사도 검색
            logger.warning(f"Paper '{paper.title}' has no topics, falling back to general similarity")
            return self.get_similar_papers(paper, limit, exclude_self)

        # 공통 토픽을 가진 논문들 중에서 유사도 검색
        queryset = Paper.objects.filter(
            embedding__isnull=False,
            topics__in=paper_topics  # 하나 이상의 공통 토픽
        ).distinct().annotate(
            distance=CosineDistance('embedding', paper.embedding)
        ).order_by('distance')

        if exclude_self:
            queryset = queryset.exclude(id=paper.id)

        queryset = queryset[:limit]

        papers_with_score = []
        for p in queryset:
            p.similarity_score = 1 - p.distance
            papers_with_score.append(p)

        logger.info(
            f"Found {len(papers_with_score)} similar papers with common topics "
            f"for '{paper.title[:50]}...'"
        )

        return papers_with_score


# 싱글톤 인스턴스
_recommender = None


def get_recommender() -> PaperRecommender:
    """PaperRecommender 싱글톤 인스턴스 반환"""
    global _recommender
    if _recommender is None:
        _recommender = PaperRecommender()
    return _recommender


def recommend_similar_papers(paper, limit=10, category_filter=False, topic_filter=False):
    """
    편의 함수: 유사 논문 추천

    Args:
        paper: 기준 논문
        limit (int): 추천 개수
        category_filter (bool): 동일 카테고리 필터링
        topic_filter (bool): 공통 토픽 필터링

    Returns:
        list: 추천 논문 목록 (similarity_score 포함)
    """
    recommender = get_recommender()

    if topic_filter:
        return recommender.get_similar_papers_by_topics(paper, limit)
    elif category_filter:
        return recommender.get_similar_papers_by_category(paper, limit)
    else:
        return recommender.get_similar_papers(paper, limit)
