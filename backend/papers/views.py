import logging
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Paper, PaperSummary
from .serializers import (
    PaperListSerializer,
    PaperDetailSerializer,
    PaperSummarySerializer,
    RecommendedPaperSerializer
)
from .utils import generate_summary, recommend_similar_papers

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

    @swagger_auto_schema(
        method='get',
        operation_summary="유사 논문 추천",
        operation_description="코사인 유사도 기반으로 유사한 논문을 추천합니다",
        manual_parameters=[
            openapi.Parameter(
                'limit',
                openapi.IN_QUERY,
                description='추천할 논문 개수 (기본값: 10, 최대: 50)',
                type=openapi.TYPE_INTEGER,
                default=10
            ),
            openapi.Parameter(
                'category',
                openapi.IN_QUERY,
                description='동일 카테고리 내에서만 추천할지 여부',
                type=openapi.TYPE_BOOLEAN,
                default=False
            ),
            openapi.Parameter(
                'topics',
                openapi.IN_QUERY,
                description='공통 토픽을 가진 논문만 추천할지 여부',
                type=openapi.TYPE_BOOLEAN,
                default=False
            ),
        ],
        responses={
            200: openapi.Response(
                description="추천 논문 목록",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'count': openapi.Schema(type=openapi.TYPE_INTEGER, description='추천된 논문 개수'),
                        'results': openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(type=openapi.TYPE_OBJECT),
                            description='추천 논문 목록 (similarity_score 포함)'
                        )
                    }
                )
            ),
            400: "임베딩이 없는 논문",
            500: "서버 오류"
        }
    )
    @action(detail=True, methods=['get'], url_path='recommendations')
    def get_recommendations(self, request, pk=None):
        """
        코사인 유사도 기반 유사 논문 추천

        GET /api/papers/{id}/recommendations?limit=10&category=true&topics=false

        Query Parameters:
            - limit (int): 추천 개수 (기본값: 10, 최대: 50)
            - category (bool): 동일 카테고리 필터링 (기본값: false)
            - topics (bool): 공통 토픽 필터링 (기본값: false)

        Returns:
            - 유사도 순으로 정렬된 논문 목록
            - 각 논문에 similarity_score 포함 (0~1, 높을수록 유사)
        """
        paper = self.get_object()

        # 파라미터 파싱
        limit = int(request.query_params.get('limit', 10))
        category_filter = request.query_params.get('category', 'false').lower() == 'true'
        topic_filter = request.query_params.get('topics', 'false').lower() == 'true'

        # limit 제한
        if limit > 50:
            limit = 50
        elif limit < 1:
            limit = 10

        try:
            # 추천 알고리즘 실행
            recommended_papers = recommend_similar_papers(
                paper=paper,
                limit=limit,
                category_filter=category_filter,
                topic_filter=topic_filter
            )

            # Serialize
            serializer = RecommendedPaperSerializer(recommended_papers, many=True)

            logger.info(
                f"Recommended {len(recommended_papers)} papers for paper {paper.id} "
                f"(category_filter={category_filter}, topic_filter={topic_filter})"
            )

            return Response({
                'count': len(recommended_papers),
                'results': serializer.data
            })

        except ValueError as e:
            # 임베딩이 없는 경우
            logger.warning(f"Recommendation failed for paper {paper.id}: {str(e)}")
            return Response(
                {
                    'error': str(e),
                    'detail': '이 논문에는 아직 임베딩이 생성되지 않았습니다.'
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception as e:
            logger.error(f"Unexpected error in recommendations: {str(e)}")
            return Response(
                {
                    'error': '추천 시스템 오류가 발생했습니다.',
                    'detail': str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
