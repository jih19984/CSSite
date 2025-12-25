import logging
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from pgvector.django import CosineDistance

from .models import Document, DocumentSummary
from .serializers import (
    DocumentSerializer,
    DocumentDetailSerializer,
    DocumentUploadSerializer,
    DocumentSummarySerializer
)
from .utils import extract_text_from_pdf, generate_summary
from videos.utils.embedding import generate_embedding

# papers 앱의 모델과 시리얼라이저 임포트
from papers.models import Paper
from papers.serializers import PaperListSerializer
from users.models import UserActivityHistory
from users.utils import log_user_activity


logger = logging.getLogger(__name__)


class DocumentViewSet(viewsets.ModelViewSet):
    """
    PDF 문서 ViewSet

    list: 문서 목록 조회
    retrieve: 문서 상세 조회 (요약 포함)
    create: PDF 파일 업로드 및 텍스트 추출
    destroy: 문서 삭제
    """

    queryset = Document.objects.all()
    permission_classes = [AllowAny]
    parser_classes = [MultiPartParser, FormParser]

    def get_serializer_class(self):
        """액션에 따라 다른 Serializer 사용"""
        if self.action == 'create':
            return DocumentUploadSerializer
        elif self.action == 'retrieve':
            return DocumentDetailSerializer
        return DocumentSerializer

    @swagger_auto_schema(
        operation_summary="PDF 문서 업로드",
        operation_description="PDF 파일을 업로드하고 동기적으로 텍스트를 추출합니다",
        request_body=DocumentUploadSerializer,
        responses={
            201: DocumentDetailSerializer,
            400: "잘못된 요청"
        }
    )
    def create(self, request, *args, **kwargs):
        """PDF 파일 업로드 (동기 텍스트 추출)"""

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        uploaded_file = serializer.validated_data['file']
        title = serializer.validated_data.get('title', uploaded_file.name.replace('.pdf', ''))
        extract_text_flag = serializer.validated_data.get('extract_text', True)

        # 문서 생성 (상태: pending)
        document = Document.objects.create(
            title=title,
            file=uploaded_file,
            file_name=uploaded_file.name,
            file_size=uploaded_file.size,
            extraction_status=Document.ExtractionStatus.PENDING # 초기 상태
        )

        # 동기적으로 텍스트 추출
        if extract_text_flag:
            logger.info(f"Starting synchronous text extraction for document {document.id}")
            try:
                # 유틸리티 함수 호출 (파일 객체 또는 경로 전달)
                extracted_text = extract_text_from_pdf(document.file)
                
                document.extracted_text = extracted_text
                document.extraction_status = Document.ExtractionStatus.COMPLETED
                document.extraction_error = ''
                document.task_id = 'sync_execution'
                document.save()
                
            except Exception as e:
                logger.error(f"Text extraction failed: {e}")
                document.extraction_status = Document.ExtractionStatus.FAILED
                document.extraction_error = str(e)
                document.task_id = 'sync_execution_failed'
                document.save()
                # 실패하더라도 문서는 생성되었으므로 201 반환 (상태 필드로 확인 가능)

        return Response(
            DocumentDetailSerializer(document).data,
            status=status.HTTP_201_CREATED
        )

    @swagger_auto_schema(
        method='get',
        operation_summary="텍스트 추출 상태 확인",
        operation_description="비동기 텍스트 추출 작업의 현재 상태를 확인합니다",
        responses={
            200: openapi.Response(
                description="추출 상태",
                examples={
                    "application/json": {
                        "extraction_status": "completed",
                        "page_count": 10,
                        "text_length": 5000
                    }
                }
            )
        }
    )
    @action(detail=True, methods=['get'])
    def extraction_status(self, request, pk=None):
        """텍스트 추출 상태 확인"""
        document = self.get_object()

        response_data = {
            'extraction_status': document.extraction_status,
            'extraction_error': document.extraction_error if document.extraction_error else None,
        }

        if document.extraction_status == Document.ExtractionStatus.COMPLETED:
            response_data.update({
                'page_count': document.page_count,
                'text_length': len(document.extracted_text) if document.extracted_text else 0
            })

        return Response(response_data, status=status.HTTP_200_OK)

    @swagger_auto_schema(
        method='post',
        operation_summary="텍스트 수동 추출",
        operation_description="문서의 텍스트를 수동으로 추출합니다 (동기 처리)",
        responses={
            200: "추출 완료",
            400: "잘못된 요청"
        }
    )
    @action(detail=True, methods=['post'])
    def extract_text(self, request, pk=None):
        """텍스트 수동 추출 (동기)"""
        document = self.get_object()

        if document.extraction_status == Document.ExtractionStatus.COMPLETED:
            logger.info(f"Document {document.id} already has extracted text")
            return Response(
                DocumentDetailSerializer(document).data,
                status=status.HTTP_200_OK
            )

        logger.info(f"Starting synchronous text extraction for document {document.id}")
        
        try:
            extracted_text = extract_text_from_pdf(document.file)
            
            document.extracted_text = extracted_text
            document.extraction_status = Document.ExtractionStatus.COMPLETED
            document.extraction_error = ''
            document.task_id = 'sync_execution'
            document.save()
            
            return Response(DocumentDetailSerializer(document).data, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            document.extraction_status = Document.ExtractionStatus.FAILED
            document.extraction_error = str(e)
            document.save()
            
            return Response({'detail': f'텍스트 추출 실패: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @swagger_auto_schema(
        method='get',
        operation_summary="문서 요약 조회",
        operation_description="특정 난이도의 문서 요약을 조회합니다 (없으면 생성)",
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
            200: DocumentSummarySerializer,
            404: "텍스트를 찾을 수 없음",
            400: "잘못된 요청"
        }
    )
    @action(detail=True, methods=['get'])
    def summary(self, request, pk=None):
        """문서 요약 조회 (Lazy Loading - 없으면 생성)"""
        document = self.get_object()

        if not document.extracted_text:
            return Response(
                {'detail': '텍스트가 없습니다. 먼저 텍스트를 추출해주세요.'},
                status=status.HTTP_404_NOT_FOUND
            )

        level = request.query_params.get('level', 'basic')
        if level not in ['basic', 'intermediate', 'advanced']:
            return Response(
                {'detail': 'level은 basic, intermediate, advanced 중 하나여야 합니다'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 이미 존재하는 요약 확인
        try:
            summary = DocumentSummary.objects.get(document=document, level=level)
            return Response(DocumentSummarySerializer(summary).data)

        except DocumentSummary.DoesNotExist:
            # 요약 생성 (Lazy Loading)
            try:
                summary_text = generate_summary(
                    title=document.title,
                    text=document.extracted_text,
                    level=level
                )

                # 요약 저장
                summary = DocumentSummary.objects.create(
                    document=document,
                    level=level,
                    content=summary_text
                )

                return Response(
                    DocumentSummarySerializer(summary).data,
                    status=status.HTTP_201_CREATED
                )

            except Exception as e:
                return Response(
                    {'detail': f'요약 생성 실패: {str(e)}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

    @swagger_auto_schema(
        method='get',
        operation_summary="관련 논문 추천",
        operation_description="문서 요약을 기반으로 관련 논문을 추천합니다. (GMS 임베딩 사용)",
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
            404: "텍스트 또는 요약 없음",
            500: "임베딩 생성 실패"
        }
    )
    @action(detail=True, methods=['get'])
    def recommend_papers(self, request, pk=None):
        """문서 요약 기반 논문 추천 (Cosine Similarity with GMS)"""
        document = self.get_object()
        level = request.query_params.get('level', 'basic')

        # 1. 텍스트 및 요약 가져오기
        if not document.extracted_text:
            return Response({'detail': '텍스트가 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            summary = DocumentSummary.objects.get(document=document, level=level)
        except DocumentSummary.DoesNotExist:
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
                    object_id=document.id
                ).exists()

                if not recent_duplicate:
                    log_user_activity(
                        user=request.user,
                        activity_type=UserActivityHistory.ActivityType.RECOMMENDATION_SESSION,
                        content_object=document,
                        metadata={
                            'level': level,
                            'document_id': document.id,
                            'document_title': document.title,
                            'document_summary_id': summary.id,
                            'recommended_paper_ids': [p.id for p in recommended_papers]
                        }
                    )
            except Exception as e:
                logger.warning(f"Failed to log recommendation session: {str(e)}")

        return Response(
            PaperListSerializer(recommended_papers, many=True).data,
            status=status.HTTP_200_OK
        )
