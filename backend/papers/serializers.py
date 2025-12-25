from rest_framework import serializers
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Paper, Category, Topic, PaperSummary, PaperReview

User = get_user_model()


class CategorySerializer(serializers.ModelSerializer):
    """카테고리 Serializer"""

    class Meta:
        model = Category
        fields = ['code', 'name']


class TopicSerializer(serializers.ModelSerializer):
    """토픽 Serializer"""

    class Meta:
        model = Topic
        fields = ['id', 'name']


class PaperListSerializer(serializers.ModelSerializer):
    """논문 목록용 Serializer (간략한 정보)"""

    category = serializers.CharField(source='category.code', read_only=True)
    topics = serializers.StringRelatedField(many=True, read_only=True)

    review_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Paper
        fields = [
            'id',
            'title',
            'authors',
            'summary',
            'published_at',
            'category',
            'topics',
            'review_count',
        ]


class PaperDetailSerializer(serializers.ModelSerializer):
    """논문 상세 정보용 Serializer"""

    category = CategorySerializer(read_only=True)
    topics = TopicSerializer(many=True, read_only=True)

    class Meta:
        model = Paper
        fields = [
            'id',
            'title',
            'authors',
            'summary',
            'url',
            'published_at',
            'category',
            'topics',
            'created_at',
            'updated_at',
        ]


class PaperSummarySerializer(serializers.ModelSerializer):
    """난이도별 요약 Serializer"""

    class Meta:
        model = PaperSummary
        fields = [
            'paper_id',
            'level',
            'content',
            'generation_status',
            'generation_error',
            'use_full_text',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['generation_status', 'generation_error', 'created_at', 'updated_at']


class RecommendedPaperSerializer(serializers.ModelSerializer):
    """추천 논문용 Serializer (유사도 스코어 포함)"""

    category = serializers.CharField(source='category.code', read_only=True)
    topics = serializers.StringRelatedField(many=True, read_only=True)
    similarity_score = serializers.FloatField(read_only=True)

    class Meta:
        model = Paper
        fields = [
            'id',
            'title',
            'authors',
            'summary',
            'published_at',
            'category',
            'topics',
            'similarity_score',  # 코사인 유사도 (0~1)
        ]

class UserSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'name', 'email', 'picture']


class PaperReviewSerializer(serializers.ModelSerializer):
    user = UserSummarySerializer(read_only=True)
    # 서버에서 논문의 제목도 포함해서 보내주도록 설정
    paper = PaperListSerializer(read_only=True)

    class Meta:
        model = PaperReview
        fields = ['id', 'user', 'paper', 'rating', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'paper', 'created_at', 'updated_at']