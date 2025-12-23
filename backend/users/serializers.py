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

    class Meta:
        model = UserActivityHistory
        fields = [
            'id',
            'activity_type',
            'activity_type_display',
            'content_type_name',
            'object_id',
            'metadata',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']

    def get_content_type_name(self, obj):
        """관련 객체의 모델명 반환"""
        if obj.content_type:
            return obj.content_type.model
        return None
