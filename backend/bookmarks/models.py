from django.db import models
from django.conf import settings


class Bookmark(models.Model):
    """논문 북마크"""

    paper = models.ForeignKey(
        'papers.Paper',
        on_delete=models.CASCADE,
        related_name='bookmarks'
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookmarks'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'bookmarks'
        verbose_name = 'Bookmark'
        verbose_name_plural = 'Bookmarks'
        unique_together = ['paper', 'user']  # 한 사용자는 논문당 하나의 북마크만
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.name} - {self.paper.title[:50]}"
