from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
from django.shortcuts import get_object_or_404
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
from django.conf import settings
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from .serializers import (
    UserSerializer,
    UserRegistrationSerializer,
    UserLoginSerializer,
    GoogleAuthSerializer,
    TokenSerializer,
    UserActivityHistorySerializer
)
from .models import UserActivityHistory
from .utils import get_user_recent_activities, get_user_activity_stats
from papers.serializers import PaperReviewSerializer

User = get_user_model()


def get_tokens_for_user(user):
    """사용자에 대한 JWT 토큰 생성"""
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class RegisterView(generics.CreateAPIView):
    """
    회원가입 엔드포인트
    POST /api/auth/register/
    """
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]

    @swagger_auto_schema(
        operation_summary="신규 사용자 등록",
        operation_description="이메일과 비밀번호로 새로운 사용자 계정 생성",
        responses={
            201: openapi.Response(
                description="사용자 생성 성공",
                schema=TokenSerializer
            ),
            400: "잘못된 요청 - 유효성 검사 오류"
        }
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # 토큰 생성
        tokens = get_tokens_for_user(user)

        # 사용자 데이터와 토큰 반환
        return Response({
            'user': UserSerializer(user).data,
            'access': tokens['access'],
            'refresh': tokens['refresh']
        }, status=status.HTTP_201_CREATED)


@swagger_auto_schema(
    method='post',
    operation_summary="사용자 로그인",
    operation_description="이메일과 비밀번호로 로그인하여 JWT 토큰 발급",
    request_body=UserLoginSerializer,
    responses={
        200: openapi.Response(
            description="로그인 성공",
            schema=TokenSerializer
        ),
        401: "인증 실패 - 잘못된 인증 정보"
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    로그인 엔드포인트
    POST /api/auth/login/
    """
    serializer = UserLoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    email = serializer.validated_data['email']
    password = serializer.validated_data['password']

    # 사용자 인증
    user = authenticate(request, username=email, password=password)

    if user is None:
        return Response(
            {'detail': '이메일 또는 비밀번호가 올바르지 않습니다'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    if not user.is_active:
        return Response(
            {'detail': '비활성화된 계정입니다'},
            status=status.HTTP_401_UNAUTHORIZED
        )

    # 토큰 생성
    tokens = get_tokens_for_user(user)

    return Response({
        'user': UserSerializer(user).data,
        'access': tokens['access'],
        'refresh': tokens['refresh']
    }, status=status.HTTP_200_OK)


@swagger_auto_schema(
    method='post',
    operation_summary="로그아웃",
    operation_description="Refresh 토큰을 블랙리스트에 추가하여 로그아웃",
    request_body=openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=['refresh'],
        properties={
            'refresh': openapi.Schema(type=openapi.TYPE_STRING, description='Refresh 토큰')
        }
    ),
    responses={
        205: "토큰 블랙리스트 등록 성공",
        400: "잘못된 요청 - 유효하지 않은 토큰"
    }
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """
    로그아웃 엔드포인트 - Refresh 토큰을 블랙리스트에 추가
    POST /api/auth/logout/
    """
    try:
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response(
                {'detail': 'Refresh 토큰이 필요합니다'},
                status=status.HTTP_400_BAD_REQUEST
            )

        token = RefreshToken(refresh_token)
        token.blacklist()

        return Response(
            {'detail': '로그아웃되었습니다'},
            status=status.HTTP_205_RESET_CONTENT
        )
    except Exception as e:
        return Response(
            {'detail': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@swagger_auto_schema(
    method='get',
    operation_summary="현재 사용자 조회",
    operation_description="인증된 사용자의 프로필 정보 조회",
    responses={
        200: UserSerializer,
        401: "인증 실패"
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me_view(request):
    """
    현재 인증된 사용자 정보 조회 엔드포인트
    GET /api/auth/me/
    """
    serializer = UserSerializer(request.user)
    return Response(serializer.data, status=status.HTTP_200_OK)


@swagger_auto_schema(
    method='post',
    operation_summary="Google OAuth 로그인",
    operation_description="Google OAuth 토큰을 사용하여 로그인 또는 회원가입",
    request_body=GoogleAuthSerializer,
    responses={
        200: openapi.Response(
            description="로그인/회원가입 성공",
            schema=TokenSerializer
        ),
        400: "잘못된 요청 - 유효하지 않은 토큰"
    }
)
@api_view(['POST'])
@permission_classes([AllowAny])
def google_auth_view(request):
    """
    Google OAuth 인증 엔드포인트
    POST /api/auth/google/
    """
    serializer = GoogleAuthSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    print(f"DEBUG: Google Auth View Called. Data: {request.data.keys()}")

    token = serializer.validated_data['token']

    try:
        # Google 토큰 검증 (5초의 시간 오차 허용)
        idinfo = id_token.verify_oauth2_token(
            token,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID,
            clock_skew_in_seconds=5
        )

        # 사용자 정보 추출
        email = idinfo.get('email')
        name = idinfo.get('name')
        picture = idinfo.get('picture')

        if not email:
            return Response(
                {'detail': 'Google에서 이메일 정보를 제공하지 않았습니다'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 사용자 조회 또는 생성
        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'name': name or email.split('@')[0],
                'picture': picture
            }
        )

        # 기존 사용자의 프로필 사진이 변경된 경우 업데이트
        if not created and picture and user.picture != picture:
            user.picture = picture
            user.save(update_fields=['picture'])

        # 토큰 생성
        tokens = get_tokens_for_user(user)

        return Response({
            'user': UserSerializer(user).data,
            'access': tokens['access'],
            'refresh': tokens['refresh'],
            'created': created  # 신규 가입 여부
        }, status=status.HTTP_200_OK)

    except ValueError as e:
        # 유효하지 않은 토큰
        print(f"DEBUG: Google Auth ValueError: {str(e)}")
        return Response(
            {'detail': f'유효하지 않은 Google 토큰: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        print(f"DEBUG: Google Auth Exception: {str(e)}")
        return Response(
            {'detail': f'인증 실패: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )


@swagger_auto_schema(
    method='get',
    operation_summary="사용자 활동 히스토리 조회",
    operation_description="인증된 사용자의 최근 활동 히스토리 조회",
    manual_parameters=[
        openapi.Parameter(
            'limit',
            openapi.IN_QUERY,
            description='조회할 최대 개수 (기본값: 20, 최대: 100)',
            type=openapi.TYPE_INTEGER,
            default=20
        )
    ],
    responses={
        200: openapi.Response(
            description="활동 히스토리 목록",
            schema=UserActivityHistorySerializer(many=True)
        ),
        401: "인증 실패"
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def activity_history_view(request):
    """
    사용자 활동 히스토리 조회
    GET /api/auth/activity-history/
    """
    limit = int(request.query_params.get('limit', 20))
    if limit > 100:
        limit = 100

    activities = get_user_recent_activities(request.user, limit=limit)
    serializer = UserActivityHistorySerializer(activities, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


@swagger_auto_schema(
    method='get',
    operation_summary="사용자 활동 통계 조회",
    operation_description="인증된 사용자의 최근 활동 통계 (기본 30일)",
    manual_parameters=[
        openapi.Parameter(
            'days',
            openapi.IN_QUERY,
            description='통계 기간 (일 단위, 기본값: 30)',
            type=openapi.TYPE_INTEGER,
            default=30
        )
    ],
    responses={
        200: openapi.Response(
            description="활동 유형별 카운트",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                additional_properties=openapi.Schema(type=openapi.TYPE_INTEGER)
            )
        ),
        401: "인증 실패"
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def activity_stats_view(request):
    """
    사용자 활동 통계 조회
    GET /api/auth/activity-stats/
    """
    days = int(request.query_params.get('days', 30))
    if days > 365:
        days = 365

    stats = get_user_activity_stats(request.user, days=days)

    return Response(stats, status=status.HTTP_200_OK)


@swagger_auto_schema(
    method='get',
    operation_summary="사용자 활동 상세 조회",
    operation_description="특정 활동의 상세 정보를 조회합니다.",
    responses={
        200: UserActivityHistorySerializer,
        404: "활동을 찾을 수 없음"
    }
)
@swagger_auto_schema(
    method='delete',
    operation_summary="사용자 활동 삭제",
    operation_description="특정 활동 히스토리를 삭제합니다.",
    responses={
        204: "삭제 성공",
        404: "활동을 찾을 수 없음"
    }
)
@api_view(['GET', 'DELETE'])
@permission_classes([IsAuthenticated])
def activity_history_detail(request, pk):
    """
    사용자 활동 상세 조회 및 삭제
    GET /api/auth/activity-history/{pk}/
    DELETE /api/auth/activity-history/{pk}/
    """
    activity = get_object_or_404(UserActivityHistory, pk=pk, user=request.user)

    if request.method == 'DELETE':
        activity.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    serializer = UserActivityHistorySerializer(activity)
    
    # 추가 데이터 로드 (추천 세션인 경우)
    data = serializer.data
    
    if activity.activity_type == UserActivityHistory.ActivityType.RECOMMENDATION_SESSION:
        # 1. 추천 논문 목록 로드
        if 'recommended_paper_ids' in activity.metadata:
            from papers.models import Paper
            from papers.serializers import PaperListSerializer
            
            paper_ids = activity.metadata['recommended_paper_ids']
            papers = Paper.objects.filter(id__in=paper_ids)
            # 순서 보장을 위해 list comprehension 사용
            paper_map = {p.id: p for p in papers}
            ordered_papers = [paper_map[pid] for pid in paper_ids if pid in paper_map]
            
            data['recommendations'] = PaperListSerializer(ordered_papers, many=True).data

        # 2. 요약 내용 로드
        if 'transcript_summary_id' in activity.metadata:
            from videos.models import TranscriptSummary
            try:
                summary = TranscriptSummary.objects.get(id=activity.metadata['transcript_summary_id'])
                data['summary_content'] = summary.content
            except TranscriptSummary.DoesNotExist:
                data['summary_content'] = None
        
        elif 'document_summary_id' in activity.metadata:
            from documents.models import DocumentSummary
            try:
                summary = DocumentSummary.objects.get(id=activity.metadata['document_summary_id'])
                data['summary_content'] = summary.content
            except DocumentSummary.DoesNotExist:
                data['summary_content'] = None

    return Response(data, status=status.HTTP_200_OK)


@swagger_auto_schema(
    method='get',
    operation_summary="나의 리뷰 목록 조회",
    operation_description="현재 로그인한 사용자가 작성한 모든 리뷰를 조회합니다.",
    responses={
        200: PaperReviewSerializer(many=True),
        401: "인증 실패"
    }
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_reviews_view(request):
    """
    나의 리뷰 목록 조회
    GET /api/auth/my-reviews/
    """
    from papers.models import PaperReview

    reviews = PaperReview.objects.filter(user=request.user).select_related('paper').order_by('-created_at')
    serializer = PaperReviewSerializer(reviews, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
