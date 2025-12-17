import logging
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend

from .models import Paper, PaperSummary
from .serializers import (
    PaperListSerializer,
    PaperDetailSerializer,
    PaperSummarySerializer
)
from .utils import generate_summary

logger = logging.getLogger(__name__)


class PaperViewSet(viewsets.ReadOnlyModelViewSet):
    """
    논문 ViewSet

    list: 논문 목록 조회 (페이지네이션, 필터링 지원)
    retrieve: 논문 상세 조회
    """

    queryset = Paper.objects.all()
    permission_classes = [AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'topics']
    search_fields = ['title', 'authors', 'summary']
    ordering_fields = ['published_at', 'created_at']
    ordering = ['-published_at']

    def get_serializer_class(self):
        """액션에 따라 다른 Serializer 사용"""
        if self.action == 'retrieve':
            return PaperDetailSerializer
        return PaperListSerializer

    def get_queryset(self):
        """
        쿼리셋 필터링
        - category: 카테고리 코드로 필터링 (예: cs.AI)
        - topic: 토픽 이름으로 필터링 (예: Transformer)
        """
        queryset = Paper.objects.select_related('category').prefetch_related('topics')

        # 카테고리 필터링
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category__code=category)

        # 토픽 필터링
        topic = self.request.query_params.get('topic', None)
        if topic:
            queryset = queryset.filter(topics__name=topic)

        return queryset

    @action(detail=True, methods=['get'], url_path='summary')
    def get_summary(self, request, pk=None):
        """
        난이도별 요약 조회 (Lazy Loading)

        GET /api/papers/{id}/summary?level=basic

        1. DB에 요약이 있으면 즉시 반환
        2. 없으면 LLM으로 생성 후 DB에 저장하고 반환
        """
        paper = self.get_object()
        level = request.query_params.get('level', None)

        # 레벨 파라미터 검증
        if not level:
            return Response(
                {
                    'error': 'level parameter is required',
                    'valid_levels': ['basic', 'intermediate', 'advanced']
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if level not in ['basic', 'intermediate', 'advanced']:
            return Response(
                {
                    'error': f'Invalid level: {level}',
                    'valid_levels': ['basic', 'intermediate', 'advanced']
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        # 1. DB에서 캐시된 요약 조회
        try:
            summary_obj = PaperSummary.objects.get(paper=paper, level=level)
            logger.info(f"Cache hit for paper {paper.id}, level {level}")
            serializer = PaperSummarySerializer(summary_obj)
            return Response(serializer.data)

        except PaperSummary.DoesNotExist:
            # 2. 캐시 미스 - LLM으로 요약 생성
            logger.info(f"Cache miss for paper {paper.id}, level {level}. Generating...")

            try:
                # LLM 요약 생성
                generated_content = generate_summary(
                    title=paper.title,
                    summary=paper.summary,
                    level=level
                )

                # DB에 저장 (캐싱)
                summary_obj = PaperSummary.objects.create(
                    paper=paper,
                    level=level,
                    content=generated_content
                )

                logger.info(f"Successfully generated and cached summary for paper {paper.id}, level {level}")

                serializer = PaperSummarySerializer(summary_obj)
                return Response(serializer.data, status=status.HTTP_201_CREATED)

            except ValueError as e:
                # 유효성 검증 오류
                logger.error(f"Validation error: {str(e)}")
                return Response(
                    {'error': str(e)},
                    status=status.HTTP_400_BAD_REQUEST
                )

            except Exception as e:
                # LLM API 호출 실패 등
                logger.error(f"Failed to generate summary: {str(e)}")
                return Response(
                    {
                        'error': '요약 생성에 실패했습니다. 잠시 후 다시 시도해주세요.',
                        'detail': str(e)
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
