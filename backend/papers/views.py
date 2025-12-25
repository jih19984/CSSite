import logging
from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .models import Paper, PaperSummary, Bookmark, PaperReview
from .serializers import (
    PaperListSerializer,
    PaperDetailSerializer,
    PaperSummarySerializer,
    RecommendedPaperSerializer,
    PaperReviewSerializer
)
from .utils import recommend_similar_papers, generate_summary, fetch_arxiv_full_text
from users.models import UserActivityHistory
from users.utils import log_user_activity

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
    ordering_fields = ['published_at', 'created_at', 'review_count']
    ordering = ['-published_at']

    def get_serializer_class(self):
        """액션에 따라 다른 Serializer 사용"""
        if self.action == 'retrieve':
            return PaperDetailSerializer
        return PaperListSerializer

    def get_queryset(self):
        """
        쿼리셋 필터링 및 어노테이션
        - category: 카테고리 코드로 필터링 (예: cs.AI)
        - topic: 토픽 이름으로 필터링 (예: Transformer)
        - review_count: 리뷰 개수로 정렬 가능하도록 어노테이트
        """
        from django.db.models import Count
        queryset = Paper.objects.select_related('category').prefetch_related('topics').annotate(
            review_count=Count('paper_reviews')
        ).order_by('-published_at')

        # 카테고리 필터링
        category = self.request.query_params.get('category', None)
        if category:
            queryset = queryset.filter(category__code=category)

        # 토픽 필터링
        topic = self.request.query_params.get('topic', None)
        if topic:
            queryset = queryset.filter(topics__name=topic)

        return queryset

    @swagger_auto_schema(
        method='get',
        operation_summary="논문 요약 조회",
        operation_description="난이도별 논문 요약을 동기로 조회/생성합니다.",
        manual_parameters=[
            openapi.Parameter(
                'level',
                openapi.IN_QUERY,
                description='요약 난이도',
                type=openapi.TYPE_STRING,
                required=True,
                enum=['basic', 'intermediate', 'advanced']
            ),
            openapi.Parameter(
                'use_full_text',
                openapi.IN_QUERY,
                description='논문 전문(full text) 사용 여부. true면 arXiv에서 PDF를 다운로드하여 전문 사용 (기본값: false, abstract만 사용)',
                type=openapi.TYPE_BOOLEAN,
                required=False,
                default=False
            ),
        ],
        responses={
            200: PaperSummarySerializer,
            400: "잘못된 요청",
            500: "요약 생성 실패"
        }
    )
    @action(detail=True, methods=['get'], url_path='summary')
    def get_summary(self, request, pk=None):
        """
        난이도별 요약 조회 (동기 처리)

        GET /api/papers/{id}/summary?level=basic&use_full_text=true

        Query Parameters:
            - level (required): basic/intermediate/advanced
            - use_full_text (optional): true이면 논문 전문 사용 (기본값: false, abstract 사용)

        응답:
            - 200: 요약이 이미 완료됨 (content 포함)
            - 400: 잘못된 요청
        """
        paper = self.get_object()
        level = request.query_params.get('level', None)
        use_full_text = request.query_params.get('use_full_text', 'false').lower() == 'true'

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

        # 1. DB에서 요약 조회
        try:
            summary_obj = PaperSummary.objects.get(paper=paper, level=level)
            if summary_obj.generation_status == PaperSummary.GenerationStatus.COMPLETED:
                serializer = PaperSummarySerializer(summary_obj)
                return Response(serializer.data, status=status.HTTP_200_OK)
        except PaperSummary.DoesNotExist:
            pass

        # 2. 동기 요약 생성
        logger.info(f"Starting synchronous summary generation for paper {paper.id}, level {level}, use_full_text={use_full_text}")

        try:
            # 요약할 텍스트 결정 (전문 vs 초록)
            text_to_summarize = paper.summary
            if use_full_text:
                if paper.full_text:
                    text_to_summarize = paper.full_text
                else:
                    try:
                        logger.info(f"Fetching full text from arXiv: {paper.url}")
                        fetched_text = fetch_arxiv_full_text(paper.url)
                        paper.full_text = fetched_text
                        paper.save(update_fields=['full_text'])
                        text_to_summarize = fetched_text
                    except Exception as e:
                        logger.warning(f"Failed to fetch full text: {e}. Using abstract instead.")

            # 동기적으로 요약 생성 수행
            generated_content = generate_summary(
                title=paper.title,
                summary=text_to_summarize,
                level=level
            )

            # 결과 저장
            summary_obj, created = PaperSummary.objects.update_or_create(
                paper=paper,
                level=level,
                defaults={
                    'content': generated_content,
                    'generation_status': PaperSummary.GenerationStatus.COMPLETED,
                    'generation_error': '',
                    'task_id': 'sync_execution',
                    'use_full_text': use_full_text
                }
            )

            # 사용자 활동 로깅
            if request.user.is_authenticated:
                try:
                    log_user_activity(
                        user=request.user,
                        activity_type=UserActivityHistory.ActivityType.PAPER_SUMMARY_REQUESTED,
                        content_object=paper,
                        metadata={'level': level, 'use_full_text': use_full_text, 'task_id': 'sync_execution'}
                    )
                except Exception as e:
                    logger.warning(f"Failed to log activity: {str(e)}")

            return Response(PaperSummarySerializer(summary_obj).data, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
            
            # 실패 상태 기록
            PaperSummary.objects.update_or_create(
                paper=paper,
                level=level,
                defaults={
                    'generation_status': PaperSummary.GenerationStatus.FAILED,
                    'generation_error': str(e),
                    'task_id': 'sync_execution_failed'
                }
            )
            
            return Response(
                {'detail': f'요약 생성 실패: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @swagger_auto_schema(
        method='post',
        operation_summary="논문 북마크 토글",
        operation_description="논문을 북마크에 추가하거나 제거합니다.",
        responses={
            200: openapi.Response(
                description="북마크 상태 변경 성공",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'status': openapi.Schema(type=openapi.TYPE_STRING, description='bookmarked 또는 unbookmarked'),
                        'bookmarked': openapi.Schema(type=openapi.TYPE_BOOLEAN)
                    }
                )
            ),
            401: "인증되지 않은 사용자"
        }
    )
    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def bookmark(self, request, pk=None):
        paper = self.get_object()
        user = request.user
        
        # 북마크 토글 (생성 또는 삭제)
        bookmark, created = Bookmark.objects.get_or_create(user=user, paper=paper)
        
        if not created:
            bookmark.delete()
            return Response({'status': 'unbookmarked', 'bookmarked': False}, status=status.HTTP_200_OK)
        
        # 사용자 활동 로깅 (북마크 생성 시)
        try:
            log_user_activity(
                user=user,
                activity_type=UserActivityHistory.ActivityType.PAPER_BOOKMARKED,
                content_object=paper,
                metadata={'bookmark_id': bookmark.id}
            )
        except Exception as e:
            # 모델에 PAPER_BOOKMARKED가 없거나 로깅 실패 시 로그만 남김
            logger.warning(f"Failed to log bookmark activity: {str(e)}")

        return Response({'status': 'bookmarked', 'bookmarked': True}, status=status.HTTP_201_CREATED)

    @swagger_auto_schema(
        method='get',
        operation_summary="북마크한 논문 목록",
        operation_description="사용자가 북마크한 논문 목록을 조회합니다.",
        responses={
            200: PaperListSerializer(many=True)
        }
    )
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def bookmarks(self, request):
        """북마크한 논문 목록 조회"""
        # 현재 사용자가 북마크한 논문의 ID 목록
        bookmarked_paper_ids = Bookmark.objects.filter(user=request.user).values_list('paper_id', flat=True)
        
        # 기존 쿼리셋(필터링, 정렬 포함)을 기반으로 북마크된 논문만 필터링
        queryset = self.get_queryset().filter(id__in=bookmarked_paper_ids)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        method='get',
        operation_summary="논문 리뷰 목록 조회",
        operation_description="특정 논문에 대한 모든 리뷰를 조회합니다.",
        responses={200: PaperReviewSerializer(many=True)}
    )
    @action(detail=True, methods=['get'], url_path='reviews', permission_classes=[AllowAny])
    def list_reviews(self, request, pk=None):
        paper = self.get_object()
        reviews = paper.paper_reviews.all().select_related('user')
        serializer = PaperReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    @swagger_auto_schema(
        method='post',
        operation_summary="논문 리뷰 작성",
        operation_description="특정 논문에 대한 리뷰를 작성합니다. 사용자는 논문당 하나의 리뷰만 작성할 수 있습니다.",
        request_body=PaperReviewSerializer,
        responses={
            201: PaperReviewSerializer,
            400: "이미 리뷰를 작성했거나 잘못된 요청",
            401: "인증되지 않은 사용자"
        }
    )
    @action(detail=True, methods=['post'], url_path='reviews/create', permission_classes=[IsAuthenticated])
    def create_review(self, request, pk=None):
        paper = self.get_object()
        user = request.user

        # 이미 리뷰를 작성했는지 확인
        if PaperReview.objects.filter(paper=paper, user=user).exists():
            return Response({'detail': '이미 이 논문에 대한 리뷰를 작성했습니다.'}, status=status.HTTP_400_BAD_REQUEST)

        serializer = PaperReviewSerializer(data=request.data)
        if serializer.is_valid():
            # user와 paper 정보를 추가하여 저장
            serializer.save(user=user, paper=paper)

            # 사용자 활동 로깅
            try:
                log_user_activity(
                    user=user,
                    activity_type=UserActivityHistory.ActivityType.PAPER_REVIEW_CREATED,
                    content_object=paper,
                    metadata={
                        'review_id': serializer.instance.id,
                        'rating': serializer.validated_data.get('rating')
                    }
                )
            except Exception as e:
                logger.warning(f"Failed to log activity for review creation: {str(e)}")

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        method='patch',
        operation_summary="논문 리뷰 수정",
        operation_description="자신이 작성한 논문 리뷰를 수정합니다.",
        request_body=PaperReviewSerializer,
        responses={
            200: PaperReviewSerializer,
            403: "본인의 리뷰만 수정할 수 있습니다",
            404: "리뷰를 찾을 수 없습니다",
            401: "인증되지 않은 사용자"
        }
    )
    @action(detail=True, methods=['patch'], url_path='reviews/(?P<review_id>[^/.]+)/update', permission_classes=[IsAuthenticated])
    def update_review(self, request, pk=None, review_id=None):
        paper = self.get_object()
        user = request.user

        try:
            review = PaperReview.objects.get(id=review_id, paper=paper)
        except PaperReview.DoesNotExist:
            return Response({'detail': '리뷰를 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

        # 본인의 리뷰인지 확인
        if review.user != user:
            return Response({'detail': '본인의 리뷰만 수정할 수 있습니다.'}, status=status.HTTP_403_FORBIDDEN)

        serializer = PaperReviewSerializer(review, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()

            # 사용자 활동 로깅
            try:
                log_user_activity(
                    user=user,
                    activity_type=UserActivityHistory.ActivityType.PAPER_REVIEW_UPDATED,
                    content_object=paper,
                    metadata={
                        'review_id': review.id,
                        'rating': serializer.validated_data.get('rating', review.rating)
                    }
                )
            except Exception as e:
                logger.warning(f"Failed to log activity for review update: {str(e)}")

            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @swagger_auto_schema(
        method='delete',
        operation_summary="논문 리뷰 삭제",
        operation_description="자신이 작성한 논문 리뷰를 삭제합니다.",
        responses={
            204: "리뷰 삭제 성공",
            403: "본인의 리뷰만 삭제할 수 있습니다",
            404: "리뷰를 찾을 수 없습니다",
            401: "인증되지 않은 사용자"
        }
    )
    @action(detail=True, methods=['delete'], url_path='reviews/(?P<review_id>[^/.]+)/delete', permission_classes=[IsAuthenticated])
    def delete_review(self, request, pk=None, review_id=None):
        paper = self.get_object()
        user = request.user

        try:
            review = PaperReview.objects.get(id=review_id, paper=paper)
        except PaperReview.DoesNotExist:
            return Response({'detail': '리뷰를 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

        # 본인의 리뷰인지 확인
        if review.user != user:
            return Response({'detail': '본인의 리뷰만 삭제할 수 있습니다.'}, status=status.HTTP_403_FORBIDDEN)

        # 사용자 활동 로깅 (삭제 전)
        try:
            log_user_activity(
                user=user,
                activity_type=UserActivityHistory.ActivityType.PAPER_REVIEW_DELETED,
                content_object=paper,
                metadata={
                    'review_id': review.id,
                    'rating': review.rating
                }
            )
        except Exception as e:
            logger.warning(f"Failed to log activity for review deletion: {str(e)}")

        review.delete()
        return Response({'detail': '리뷰가 삭제되었습니다.'}, status=status.HTTP_204_NO_CONTENT)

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
    @action(detail=True, methods=['get'], url_path='recommendations', filter_backends=[])
    def get_recommendations(self, request, pk=None):
        """
        코사인 유사도 기반 유사 논문 추천

        GET /api/papers/{id}/recommendations?limit=10

        Query Parameters:
            - limit (int): 추천 개수 (기본값: 10, 최대: 50)

        Returns:
            - 유사도 순으로 정렬된 논문 목록
            - 각 논문에 similarity_score 포함 (0~1, 높을수록 유사)
        """
        paper = self.get_object()

        # 파라미터 파싱
        limit = int(request.query_params.get('limit', 10))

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
                category_filter=False,
                topic_filter=False
            )

            # Serialize
            serializer = RecommendedPaperSerializer(recommended_papers, many=True)

            logger.info(
                f"Recommended {len(recommended_papers)} papers for paper {paper.id}"
            )

            return Response({
                'count': len(recommended_papers),
                'results': serializer.data
            })

        except ValueError as e:
            # 임베딩이 없는 경우 -> 즉시 생성 시도
            logger.warning(f"Embedding missing for paper {paper.id}, generating now...")
            try:
                from config.gms_openai_client import get_gms_openai_client
                client = get_gms_openai_client()
                
                # 임베딩 생성 (Title + Summary 조합)
                text_to_embed = f"{paper.title}\n{paper.summary}"
                embedding = client.create_embedding(text_to_embed)
                
                # DB 저장
                paper.embedding = embedding
                paper.save(update_fields=['embedding'])
                
                # 다시 추천 시도
                recommended_papers = recommend_similar_papers(
                    paper=paper,
                    limit=limit,
                    category_filter=False,
                    topic_filter=False
                )
                
                serializer = RecommendedPaperSerializer(recommended_papers, many=True)
                return Response({
                    'count': len(recommended_papers),
                    'results': serializer.data
                })
                
            except Exception as inner_e:
                logger.error(f"Failed to auto-generate embedding: {str(inner_e)}")
                return Response(
                    {
                        'error': str(e),
                        'detail': '이 논문에는 아직 임베딩이 생성되지 않았으며, 자동 생성 중 오류가 발생했습니다.'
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
