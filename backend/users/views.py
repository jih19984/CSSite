from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate, get_user_model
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

    token = serializer.validated_data['token']

    try:
        # Google 토큰 검증
        idinfo = id_token.verify_oauth2_token(
            token,
            google_requests.Request(),
            settings.GOOGLE_CLIENT_ID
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
        return Response(
            {'detail': f'유효하지 않은 Google 토큰: {str(e)}'},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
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
