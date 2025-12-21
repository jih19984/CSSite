from rest_framework import serializers
from .models import Video, VideoTranscript, TranscriptSummary


class TranscriptSummarySerializer(serializers.ModelSerializer):
    """자막 요약 시리얼라이저"""

    class Meta:
        model = TranscriptSummary
        fields = ['id', 'level', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class VideoTranscriptSerializer(serializers.ModelSerializer):
    """자막 시리얼라이저"""

    summaries = TranscriptSummarySerializer(many=True, read_only=True)

    class Meta:
        model = VideoTranscript
        fields = ['id', 'raw_transcript', 'language', 'summaries', 'created_at']
        read_only_fields = ['id', 'created_at']


class VideoSerializer(serializers.ModelSerializer):
    """비디오 시리얼라이저 - 목록용"""

    has_transcript = serializers.SerializerMethodField()

    class Meta:
        model = Video
        fields = [
            'id',
            'youtube_id',
            'title',
            'channel',
            'published_at',
            'duration',
            'thumbnail_url',
            'description',
            'has_transcript',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_has_transcript(self, obj):
        """자막 존재 여부"""
        return hasattr(obj, 'transcript')


class VideoDetailSerializer(serializers.ModelSerializer):
    """비디오 상세 시리얼라이저 - 자막 포함"""

    transcript = VideoTranscriptSerializer(read_only=True)

    class Meta:
        model = Video
        fields = [
            'id',
            'youtube_id',
            'title',
            'channel',
            'published_at',
            'duration',
            'thumbnail_url',
            'description',
            'transcript',
            'created_at',
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class VideoCreateSerializer(serializers.Serializer):
    """비디오 생성용 시리얼라이저 - YouTube URL 입력"""

    url = serializers.URLField(
        required=True,
        help_text='YouTube 비디오 URL (예: https://www.youtube.com/watch?v=VIDEO_ID)'
    )
    language = serializers.CharField(
        default='en',
        max_length=10,
        required=False,
        help_text='자막 언어 코드 (기본값: en)'
    )
    extract_transcript = serializers.BooleanField(
        default=True,
        required=False,
        help_text='자막을 즉시 추출할지 여부 (기본값: True)'
    )
