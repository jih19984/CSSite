from django.db import models
from pgvector.django import VectorField


class Video(models.Model):
    """YouTube 비디오 정보"""

    youtube_id = models.CharField(
        max_length=20,
        unique=True,
        verbose_name='YouTube ID',
        help_text='YouTube 비디오 고유 ID (예: dQw4w9WgXcQ)'
    )
    title = models.CharField(max_length=500, verbose_name='제목')
    channel = models.CharField(max_length=255, verbose_name='채널명')
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name='게시일'
    )
    duration = models.IntegerField(
        null=True,
        blank=True,
        verbose_name='영상 길이 (초)',
        help_text='영상 길이를 초 단위로 저장'
    )
    thumbnail_url = models.URLField(
        max_length=500,
        null=True,
        blank=True,
        verbose_name='썸네일 URL'
    )
    description = models.TextField(
        blank=True,
        verbose_name='설명'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    class Meta:
        db_table = 'videos'
        verbose_name = 'YouTube 비디오'
        verbose_name_plural = 'YouTube 비디오'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.youtube_id} - {self.title}'


class VideoTranscript(models.Model):
    """YouTube 비디오 자막"""

    video = models.OneToOneField(
        Video,
        on_delete=models.CASCADE,
        related_name='transcript',
        verbose_name='비디오'
    )
    raw_transcript = models.TextField(
        verbose_name='원본 자막',
        help_text='YouTube에서 추출한 원본 자막 텍스트'
    )
    language = models.CharField(
        max_length=10,
        default='en',
        verbose_name='언어 코드',
        help_text='자막 언어 (예: en, ko, ja)'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')

    class Meta:
        db_table = 'video_transcripts'
        verbose_name = '비디오 자막'
        verbose_name_plural = '비디오 자막'

    def __str__(self):
        return f'{self.video.youtube_id} - {self.language}'


class TranscriptSummary(models.Model):
    """자막 요약 (난이도별)"""

    LEVEL_CHOICES = [
        ('basic', 'Basic'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    transcript = models.ForeignKey(
        VideoTranscript,
        on_delete=models.CASCADE,
        related_name='summaries',
        verbose_name='자막'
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
        db_table = 'transcript_summaries'
        verbose_name = '자막 요약'
        verbose_name_plural = '자막 요약'
        unique_together = ['transcript', 'level']
        ordering = ['level']

    def __str__(self):
        return f'{self.transcript.video.youtube_id} - {self.level}'
