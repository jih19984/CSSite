from rest_framework import viewsets, filters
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
        난이도별 요약 조회
        GET /api/papers/{id}/summary?level=basic
        """
        paper = self.get_object()
        level = request.query_params.get('level', None)

        if not level:
            return Response(
                {'error': 'level parameter is required (basic, intermediate, advanced)'},
                status=400
            )

        if level not in ['basic', 'intermediate', 'advanced']:
            return Response(
                {'error': 'Invalid level. Must be one of: basic, intermediate, advanced'},
                status=400
            )

        try:
            summary = PaperSummary.objects.get(paper=paper, level=level)
            serializer = PaperSummarySerializer(summary)
            return Response(serializer.data)
        except PaperSummary.DoesNotExist:
            return Response(
                {'error': f'Summary not found for level: {level}'},
                status=404
            )
