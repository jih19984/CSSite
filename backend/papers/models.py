from django.db import models
from pgvector.django import VectorField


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

    paper = models.ForeignKey(
        Paper,
        on_delete=models.CASCADE,
        related_name='summaries'
    )

    level = models.CharField(max_length=20, choices=LEVEL_CHOICES)
    content = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'paper_summaries'
        verbose_name = 'Paper Summary'
        verbose_name_plural = 'Paper Summaries'
        unique_together = ['paper', 'level']

    def __str__(self):
        return f"{self.paper.title} - {self.level}"
