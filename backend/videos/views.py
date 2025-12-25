import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticatedOrReadOnly
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.shortcuts import get_object_or_404
from pgvector.django import CosineDistance

from .models import Video, VideoTranscript, TranscriptSummary
from .serializers import (
    VideoSerializer,
    VideoDetailSerializer,
    VideoCreateSerializer,
    VideoTranscriptSerializer,
    TranscriptSummarySerializer
)
from .utils import extract_youtube_id
from .utils import TranscriptExtractor
from .utils.embedding import generate_embedding
from .utils.transcript_summary import generate_summary

# papers 앱의 모델과 시리얼라이저 임포트
from papers.models import Paper
from papers.serializers import PaperListSerializer
from users.models import UserActivityHistory
from users.utils import log_user_activity


logger = logging.getLogger(__name__)

class VideoViewSet(viewsets.ModelViewSet):
    """
    YouTube 비디오 ViewSet

    list: 비디오 목록 조회
    retrieve: 비디오 상세 조회 (자막 포함)
    create: YouTube URL로 비디오 등록 및 자막 추출
    destroy: 비디오 삭제
    """

    queryset = Video.objects.all()
    permission_classes = [AllowAny]

    def get_serializer_class(self):
        """액션에 따라 다른 Serializer 사용"""
        if self.action == 'create':
            return VideoCreateSerializer
        elif self.action == 'retrieve':
            return VideoDetailSerializer
        return VideoSerializer

    @swagger_auto_schema(
        operation_summary="YouTube 비디오 등록",
        operation_description="YouTube URL을 입력하여 비디오를 등록하고 자막을 추출합니다",
        request_body=VideoCreateSerializer,
        responses={
            201: VideoDetailSerializer,
            400: "잘못된 요청"
        }
    )
    def create(self, request, *args, **kwargs):
        """YouTube URL로 비디오 등록"""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        url = serializer.validated_data['url']
        language = serializer.validated_data.get('language', 'en')
        extract_transcript_flag = serializer.validated_data.get('extract_transcript', True)

        # YouTube ID 추출
        youtube_id = extract_youtube_id(url)
        if not youtube_id:
            return Response(
                {'detail': '유효하지 않은 YouTube URL입니다'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 이미 등록된 비디오인지 확인
        video, created = Video.objects.get_or_create(
            youtube_id=youtube_id,
            defaults={
                'title': f'YouTube Video: {youtube_id}',  # 임시 제목
                'channel': 'Unknown'
            }
        )

        if not created:
            return Response(
                {'detail': '이미 등록된 비디오입니다', 'video': VideoDetailSerializer(video).data},
                status=status.HTTP_200_OK
            )

        # 자막 추출
        if extract_transcript_flag:
            try:
                extractor = TranscriptExtractor()
                transcript_data = extractor.extract(youtube_id, language)

                # 비디오 제목 업데이트 (필요시 YouTube API로 가져올 수 있음)
                # 여기서는 자막에서 추론하거나 그대로 유지

                # 자막 저장 (중복 방지)
                VideoTranscript.objects.update_or_create(
                    video=video,
                    defaults={
                        'raw_transcript': transcript_data['text'],
                        'language': transcript_data['language']
                    }
                )

            except Exception as e:
                logger.error(f"자막 추출 실패 (Video ID: {youtube_id}): {e}", exc_info=True)
                # 자막 추출 실패해도 비디오는 생성됨
                return Response(
                    {
                        'detail': f'비디오는 생성되었으나 자막 추출 실패: {str(e)}',
                        'video': VideoDetailSerializer(video).data
                    },
                    status=status.HTTP_201_CREATED
                )

        return Response(
            VideoDetailSerializer(video).data,
            status=status.HTTP_201_CREATED
        )

    @swagger_auto_schema(
        method='get',
        operation_summary="비디오 자막 조회",
        operation_description="비디오의 자막을 조회합니다",
        responses={
            200: VideoTranscriptSerializer,
            404: "자막을 찾을 수 없음"
        }
    )
    @action(detail=True, methods=['get'])
    def transcript(self, request, pk=None):
        """비디오 자막 조회"""
        video = self.get_object()

        if not hasattr(video, 'transcript'):
            return Response(
                {'detail': '자막이 없습니다'},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = VideoTranscriptSerializer(video.transcript)
        return Response(serializer.data)

    @swagger_auto_schema(
        method='post',
        operation_summary="자막 추출",
        operation_description="비디오의 자막을 동기로 추출합니다",
        request_body=openapi.Schema(
            type=openapi.TYPE_OBJECT,
            properties={
                'language': openapi.Schema(
                    type=openapi.TYPE_STRING,
                    description='자막 언어 코드',
                    default='en'
                )
            }
        ),
        responses={
            200: VideoTranscriptSerializer,
            400: "잘못된 요청"
        }
    )
    @action(detail=True, methods=['post'])
    def extract_transcript(self, request, pk=None):
        """자막 추출 (비동기 처리)"""
        video = self.get_object()

        language = request.data.get('language', 'en')

        # 기존 자막이 있고 완료된 경우 즉시 반환
        if hasattr(video, 'transcript'):
            transcript = video.transcript
            if transcript.extraction_status == VideoTranscript.ExtractionStatus.COMPLETED:
                return Response(
                    VideoTranscriptSerializer(transcript).data,
                    status=status.HTTP_200_OK
                )

        logger.info(f"Starting synchronous transcript extraction for video {video.id}, language={language}")

        try:
            # 동기적으로 자막 추출 수행
            extractor = TranscriptExtractor()
            result = extractor.extract(video.youtube_id, language)
            
            raw_transcript = result['text']
            detected_language = result['language']

            # 결과 저장 (생성 또는 업데이트)
            transcript, created = VideoTranscript.objects.update_or_create(
                video=video,
                defaults={
                    'raw_transcript': raw_transcript,
                    'language': detected_language,
                    'extraction_status': VideoTranscript.ExtractionStatus.COMPLETED,
                    'extraction_error': '',
                    'task_id': 'sync_execution'
                }
            )

            return Response(
                VideoTranscriptSerializer(transcript).data,
                status=status.HTTP_200_OK
            )

        except Exception as e:
            logger.error(f"Failed to extract transcript: {e}")
            
            # 실패 상태 기록
            VideoTranscript.objects.update_or_create(
                video=video,
                defaults={
                    'extraction_status': VideoTranscript.ExtractionStatus.FAILED,
                    'extraction_error': str(e),
                    'task_id': 'sync_execution_failed'
                }
            )
            
            return Response(
                {'detail': f'자막 추출 실패: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @swagger_auto_schema(
        method='get',
        operation_summary="자막 요약 조회",
        operation_description="특정 난이도의 자막 요약을 동기로 조회/생성합니다",
        manual_parameters=[
            openapi.Parameter(
                'level',
                openapi.IN_QUERY,
                description='요약 난이도 (basic/intermediate/advanced)',
                type=openapi.TYPE_STRING,
                enum=['basic', 'intermediate', 'advanced'],
                default='basic'
            )
        ],
        responses={
            200: TranscriptSummarySerializer,
            404: "자막을 찾을 수 없음",
            400: "잘못된 요청"
        }
    )
    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        """자막 요약 조회 (비동기 처리)"""
        video = self.get_object()

        if not hasattr(video, 'transcript'):
            return Response(
                {'detail': '자막이 없습니다. 먼저 자막을 추출해주세요.'},
                status=status.HTTP_404_NOT_FOUND
            )

        level = request.query_params.get('level', 'basic')
        if level not in ['basic', 'intermediate', 'advanced']:
            return Response(
                {'detail': 'level은 basic, intermediate, advanced 중 하나여야 합니다'},
                status=status.HTTP_400_BAD_REQUEST
            )

        transcript = video.transcript

        # 자막 추출이 완료되지 않았으면 에러
        if transcript.extraction_status != VideoTranscript.ExtractionStatus.COMPLETED:
            return Response(
                {'detail': '자막 추출이 완료되지 않았습니다. 잠시 후 다시 시도해주세요.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 이미 완료된 요약이 있는지 확인
        try:
            summary = TranscriptSummary.objects.get(transcript=transcript, level=level)
            if summary.generation_status == TranscriptSummary.GenerationStatus.COMPLETED:
                return Response(
                    TranscriptSummarySerializer(summary).data,
                    status=status.HTTP_200_OK
                )
        except TranscriptSummary.DoesNotExist:
            pass

        logger.info(f"Starting synchronous summary generation for video {video.id}, level {level}")

        try:
            # 동기적으로 요약 생성 수행
            generated_content = generate_summary(
                title=video.title,
                transcript=transcript.raw_transcript,
                level=level
            )

            # 결과 저장
            summary, created = TranscriptSummary.objects.update_or_create(
                transcript=transcript,
                level=level,
                defaults={
                    'content': generated_content,
                    'generation_status': TranscriptSummary.GenerationStatus.COMPLETED,
                    'generation_error': '',
                    'task_id': 'sync_execution'
                }
            )

            return Response(
                TranscriptSummarySerializer(summary).data,
                status=status.HTTP_200_OK
            )

        except Exception as e:
            logger.error(f"Failed to generate summary: {e}")
            
            # 실패 상태 기록
            TranscriptSummary.objects.update_or_create(
                transcript=transcript,
                level=level,
                defaults={
                    'generation_status': TranscriptSummary.GenerationStatus.FAILED,
                    'generation_error': str(e),
                    'task_id': 'sync_execution_failed'
                }
            )

            return Response(
                {'detail': f'요약 생성 실패: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @swagger_auto_schema(
        method='get',
        operation_summary="관련 논문 추천",
        operation_description="비디오 요약을 기반으로 관련 논문을 추천합니다. (GMS 임베딩 사용)",
        manual_parameters=[
            openapi.Parameter(
                'level',
                openapi.IN_QUERY,
                description='요약 난이도 (basic/intermediate/advanced)',
                type=openapi.TYPE_STRING,
                default='basic'
            )
        ],
        responses={
            200: PaperListSerializer(many=True),
            404: "자막 또는 요약 없음",
            500: "임베딩 생성 실패"
        }
    )
    @action(detail=True, methods=['get'])
    def recommend_papers(self, request, pk=None):
        """비디오 요약 기반 논문 추천 (Cosine Similarity with GMS)"""
        video = self.get_object()
        level = request.query_params.get('level', 'basic')

        # 1. 자막 및 요약 가져오기
        if not hasattr(video, 'transcript'):
            return Response({'detail': '자막이 없습니다.'}, status=status.HTTP_404_NOT_FOUND)
        
        try:
            summary = TranscriptSummary.objects.get(transcript=video.transcript, level=level)
        except TranscriptSummary.DoesNotExist:
            return Response({'detail': f'{level} 난이도의 요약이 없습니다. 먼저 요약을 생성해주세요.'}, status=status.HTTP_404_NOT_FOUND)

        # 2. 임베딩 확인 및 생성 (없을 경우 GMS 사용)
        if summary.embedding is None or (hasattr(summary.embedding, '__len__') and len(summary.embedding) == 0):
            try:
                # 유틸리티를 사용하여 임베딩 생성
                embedding_vector = generate_embedding(summary.content)
                
                # DB에 저장
                summary.embedding = embedding_vector
                summary.save()
                
            except Exception as e:
                logger.error(f"Embedding generation failed: {e}")
                return Response({'detail': f'임베딩 생성 실패: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

        # 3. 코사인 유사도 기반 논문 추천
        # Paper 모델의 embedding 필드와 비교
        # CosineDistance는 0에 가까울수록 유사하므로 오름차순 정렬
        if not Paper.objects.exists():
             return Response({'detail': '등록된 논문이 없습니다.'}, status=status.HTTP_200_OK)

        recommended_papers = Paper.objects.annotate(
            distance=CosineDistance('embedding', summary.embedding)
        ).order_by('distance')[:5]  # 상위 5개 추천

        # 사용자 활동 로깅 (추천 세션 저장) -> 중복 방지 (5초 내 동일 세션 무시)
        from django.utils import timezone
        import datetime

        if request.user.is_authenticated:
            try:
                # 최근 5초 내 동일한 추천 세션이 있는지 확인
                recent_duplicate = UserActivityHistory.objects.filter(
                    user=request.user,
                    activity_type=UserActivityHistory.ActivityType.RECOMMENDATION_SESSION,
                    created_at__gte=timezone.now() - datetime.timedelta(seconds=5),
                    object_id=video.id
                ).exists()

                if not recent_duplicate:
                    log_user_activity(
                        user=request.user,
                        activity_type=UserActivityHistory.ActivityType.RECOMMENDATION_SESSION,
                        content_object=video,
                        metadata={
                            'level': level,
                            'youtube_id': video.youtube_id,
                            'video_title': video.title,
                            'transcript_summary_id': summary.id,
                            'recommended_paper_ids': [p.id for p in recommended_papers]
                        }
                    )
            except Exception as e:
                logger.warning(f"Failed to log recommendation session: {str(e)}")

        return Response(
            PaperListSerializer(recommended_papers, many=True).data,
            status=status.HTTP_200_OK
        )
