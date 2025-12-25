from rest_framework import serializers
from .models import Document, DocumentSummary


class DocumentSummarySerializer(serializers.ModelSerializer):
    """문서 요약 시리얼라이저"""

    class Meta:
        model = DocumentSummary
        fields = ['id', 'level', 'content', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class DocumentSerializer(serializers.ModelSerializer):
    """문서 시리얼라이저 - 목록용"""

    has_summaries = serializers.SerializerMethodField()

    class Meta:
        model = Document
        fields = [
            'id',
            'title',
            'file',
            'file_name',
            'file_size',
            'page_count',
            'extraction_status',
            'extraction_error',
            'has_summaries',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'file_name',
            'file_size',
            'page_count',
            'extraction_status',
            'extraction_error',
            'created_at',
            'updated_at'
        ]

    def get_has_summaries(self, obj):
        """요약 존재 여부"""
        return obj.summaries.exists()


class DocumentDetailSerializer(serializers.ModelSerializer):
    """문서 상세 시리얼라이저 - 요약 포함"""

    summaries = DocumentSummarySerializer(many=True, read_only=True)

    class Meta:
        model = Document
        fields = [
            'id',
            'title',
            'file',
            'file_name',
            'file_size',
            'page_count',
            'extracted_text',
            'extraction_status',
            'extraction_error',
            'summaries',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'file_name',
            'file_size',
            'page_count',
            'extracted_text',
            'extraction_status',
            'extraction_error',
            'created_at',
            'updated_at'
        ]


class DocumentUploadSerializer(serializers.ModelSerializer):
    """문서 업로드용 시리얼라이저"""

    file = serializers.FileField(
        required=True,
        help_text='PDF 파일 (최대 크기: 10MB)'
    )
    title = serializers.CharField(
        required=False,
        max_length=500,
        help_text='문서 제목 (미입력시 파일명 사용)'
    )
    extract_text = serializers.BooleanField(
        default=True,
        required=False,
        help_text='텍스트를 즉시 추출할지 여부 (기본값: True)'
    )

    class Meta:
        model = Document
        fields = ['file', 'title', 'extract_text']

    def validate_file(self, value):
        """파일 검증"""
        # 파일 확장자 확인
        if not value.name.lower().endswith('.pdf'):
            raise serializers.ValidationError("PDF 파일만 업로드 가능합니다.")

        # 파일 크기 확인 (100MB)
        max_size = 100 * 1024 * 1024  # 100MB
        if value.size > max_size:
            raise serializers.ValidationError(f"파일 크기는 {max_size // (1024*1024)}MB를 초과할 수 없습니다.")

        return value
