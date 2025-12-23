from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from .models import UserActivityHistory

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """사용자 모델 시리얼라이저 - 조회용"""

    class Meta:
        model = User
        fields = ['id', 'email', 'name', 'picture', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserRegistrationSerializer(serializers.ModelSerializer):
    """회원가입용 시리얼라이저"""

    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = ['email', 'name', 'password', 'password_confirm']

    def validate(self, attrs):
        """비밀번호 일치 여부 검증"""
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({
                "password": "비밀번호가 일치하지 않습니다."
            })
        return attrs

    def create(self, validated_data):
        """해시된 비밀번호로 사용자 생성"""
        # 비밀번호 확인 필드는 사용자 생성에 필요하지 않으므로 제거
        validated_data.pop('password_confirm')

        # 커스텀 매니저를 사용하여 사용자 생성
        user = User.objects.create_user(
            email=validated_data['email'],
            name=validated_data['name'],
            password=validated_data['password']
        )
        return user


class UserLoginSerializer(serializers.Serializer):
    """로그인용 시리얼라이저"""

    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        required=True,
        write_only=True,
        style={'input_type': 'password'}
    )


class GoogleAuthSerializer(serializers.Serializer):
    """Google OAuth 인증용 시리얼라이저"""

    token = serializers.CharField(required=True)


class TokenSerializer(serializers.Serializer):
    """토큰 응답용 시리얼라이저"""

    access = serializers.CharField()
    refresh = serializers.CharField()
    user = UserSerializer()


class UserActivityHistorySerializer(serializers.ModelSerializer):
    """사용자 활동 히스토리 시리얼라이저"""

    activity_type_display = serializers.CharField(
        source='get_activity_type_display',
        read_only=True
    )
    content_type_name = serializers.SerializerMethodField()
    content_title = serializers.SerializerMethodField()
    content_info = serializers.SerializerMethodField()
    description = serializers.SerializerMethodField()

    class Meta:
        model = UserActivityHistory
        fields = [
            'id',
            'activity_type',
            'activity_type_display',
            'content_type_name',
            'object_id',
            'content_title',
            'content_info',
            'description',
            'metadata',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_content_type_name(self, obj):
        """관련 객체의 모델명 반환"""
        if obj.content_type:
            return obj.content_type.model
        return None

    def get_content_title(self, obj):
        """관련 객체의 제목 반환"""
        if not obj.content_object:
            return None

        # Paper
        if hasattr(obj.content_object, 'title'):
            return obj.content_object.title

        # Video (youtube_id와 title 모두 있는 경우)
        if hasattr(obj.content_object, 'youtube_id'):
            return getattr(obj.content_object, 'title', obj.content_object.youtube_id)

        return None

    def get_content_info(self, obj):
        """관련 객체의 추가 정보 반환"""
        if not obj.content_object:
            return None

        content_obj = obj.content_object
        info = {}

        # Paper
        if obj.content_type.model == 'paper':
            info['title'] = getattr(content_obj, 'title', None)
            info['authors'] = getattr(content_obj, 'authors', None)
            info['published_at'] = getattr(content_obj, 'published_at', None)
            info['url'] = getattr(content_obj, 'url', None)

        # Video
        elif obj.content_type.model == 'video':
            info['title'] = getattr(content_obj, 'title', None)
            info['youtube_id'] = getattr(content_obj, 'youtube_id', None)
            info['channel'] = getattr(content_obj, 'channel', None)
            info['thumbnail_url'] = getattr(content_obj, 'thumbnail_url', None)

        # Document (만약 있다면)
        elif obj.content_type.model == 'document':
            info['title'] = getattr(content_obj, 'title', None)
            info['file_name'] = getattr(content_obj, 'file_name', None)

        return info if info else None

    def get_description(self, obj):
        """활동에 대한 설명 반환"""
        activity_name = obj.get_activity_type_display()
        
        if not obj.content_object:
            return f"{activity_name}"
            
        title = self.get_content_title(obj)
        if title:
            return f"{activity_name}: {title}"
            
        return activity_name
