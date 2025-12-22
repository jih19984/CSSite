from django.db import models
from pgvector.django import VectorField


class Document(models.Model):
    """PDF 문서 정보"""

    # 텍스트 추출 상태
    class ExtractionStatus(models.TextChoices):
        PENDING = 'pending', '대기 중'
        PROCESSING = 'processing', '처리 중'
        COMPLETED = 'completed', '완료'
        FAILED = 'failed', '실패'

    title = models.CharField(
        max_length=500,
        verbose_name='문서 제목',
        help_text='PDF 문서의 제목'
    )
    file = models.FileField(
        upload_to='documents/%Y/%m/%d/',
        verbose_name='PDF 파일',
        help_text='업로드된 PDF 파일'
    )
    file_name = models.CharField(
        max_length=255,
        verbose_name='파일명',
        help_text='원본 파일명'
    )
    file_size = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='파일 크기 (bytes)'
    )
    page_count = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='페이지 수'
    )
    extracted_text = models.TextField(
        blank=True,
        verbose_name='추출된 텍스트',
        help_text='PDF에서 추출한 전체 텍스트'
    )

    # 비동기 처리 상태 필드
    extraction_status = models.CharField(
        max_length=20,
        choices=ExtractionStatus.choices,
        default=ExtractionStatus.PENDING,
        verbose_name='텍스트 추출 상태'
    )
    extraction_error = models.TextField(
        blank=True,
        verbose_name='추출 실패 에러 메시지'
    )
    task_id = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Celery 태스크 ID',
        help_text='비동기 작업 추적용'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        db_table = 'documents'
        verbose_name = 'PDF 문서'
        verbose_name_plural = 'PDF 문서'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
        ]

    def __str__(self):
        return f'{self.title} ({self.file_name})'


class DocumentSummary(models.Model):
    """문서 요약 (난이도별)"""

    LEVEL_CHOICES = [
        ('basic', 'Basic'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name='summaries',
        verbose_name='문서'
    )
    level = models.CharField(
        max_length=20,
        choices=LEVEL_CHOICES,
        verbose_name='난이도',
        help_text='요약 난이도 (basic/intermediate/advanced)'
    )
    content = models.TextField(
        verbose_name='요약 내용',
        help_text='AI가 생성한 요약 텍스트'
    )

    # 임베딩 벡터 (1536차원 - GMS/OpenAI text-embedding-3-small 기준)
    embedding = VectorField(
        dimensions=1536,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        db_table = 'document_summaries'
        verbose_name = '문서 요약'
        verbose_name_plural = '문서 요약'
        unique_together = ['document', 'level']
        ordering = ['level']

    def __str__(self):
        return f'{self.document.title} - {self.level}'
