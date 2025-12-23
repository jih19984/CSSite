from django.db import models
from pgvector.django import VectorField
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator

class Category(models.Model):
    """논문 카테고리 (예: cs.AI, cs.CV)"""

    code = models.CharField(max_length=20, unique=True, primary_key=True)
    name = models.CharField(max_length=100)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def __str__(self):
        return f"{self.code} - {self.name}"


class Topic(models.Model):
    """논문 토픽 (예: Transformer, BERT)"""

    name = models.CharField(max_length=100, unique=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'topics'
        verbose_name = 'Topic'
        verbose_name_plural = 'Topics'

    def __str__(self):
        return self.name


class Paper(models.Model):
    """논문 정보"""

    title = models.CharField(max_length=500)
    authors = models.TextField()  # 쉼표로 구분된 저자 목록
    summary = models.TextField()  # 원본 abstract
    full_text = models.TextField(
        blank=True,
        null=True,
        verbose_name='논문 전문',
        help_text='arXiv PDF에서 추출한 전체 텍스트'
    )
    url = models.URLField(max_length=500)
    published_at = models.DateTimeField()

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='papers'
    )

    topics = models.ManyToManyField(
        Topic,
        related_name='papers',
        blank=True
    )

    # 임베딩 벡터 (1536차원)
    embedding = VectorField(dimensions=1536, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'papers'
        verbose_name = 'Paper'
        verbose_name_plural = 'Papers'
        ordering = ['-published_at']
        indexes = [
            models.Index(fields=['-published_at']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return self.title


class PaperSummary(models.Model):
    """난이도별 논문 요약"""

    LEVEL_CHOICES = [
        ('basic', 'Basic'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    class GenerationStatus(models.TextChoices):
        PENDING = 'pending', '대기 중'
        PROCESSING = 'processing', '처리 중'
        COMPLETED = 'completed', '완료'
        FAILED = 'failed', '실패'

    paper = models.ForeignKey(
        Paper,
        on_delete=models.CASCADE,
        related_name='summaries'
    )

    level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    content = models.TextField(blank=True)

    # 비동기 처리 상태 필드
    generation_status = models.CharField(
        max_length=20,
        choices=GenerationStatus.choices,
        default=GenerationStatus.PENDING,
        verbose_name='요약 생성 상태'
    )
    generation_error = models.TextField(
        blank=True,
        verbose_name='생성 실패 에러 메시지'
    )
    task_id = models.CharField(
        max_length=255,
        blank=True,
        verbose_name='Celery 태스크 ID',
        help_text='비동기 작업 추적용'
    )
    use_full_text = models.BooleanField(
        default=False,
        verbose_name='전문 사용 여부',
        help_text='True면 논문 전문(PDF)을 사용하여 요약 생성'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'paper_summaries'
        verbose_name = 'Paper Summary'
        verbose_name_plural = 'Paper Summaries'
        unique_together = ['paper', 'level']

    def __str__(self):
        return f"{self.paper.title} - {self.level}"
    
class Bookmark(models.Model):
    """논문 북마크"""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='paper_bookmarks')
    paper = models.ForeignKey(Paper, on_delete=models.CASCADE, related_name='paper_bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'paper_bookmarks'
        unique_together = ['user', 'paper']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user} - {self.paper}"

class PaperReview(models.Model):
    """
    논문 리뷰 모델
    """
    paper = models.ForeignKey('Paper', on_delete=models.CASCADE, related_name='paper_reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='paper_reviews')
    rating = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="1-5점 사이의 평점"
    )
    content = models.TextField(help_text="리뷰 내용")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('paper', 'user')  # 사용자는 논문당 하나의 리뷰만 작성 가능
        ordering = ['-created_at']

    def __str__(self):
        return f"Review for '{self.paper.title}' by {self.user.email}"
