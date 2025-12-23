from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class UserManager(BaseUserManager):
    """Custom user manager for email-based authentication"""

    def create_user(self, email, name, password=None, **extra_fields):
        """Create and return a regular user"""
        if not email:
            raise ValueError('Users must have an email address')

        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, name, password=None, **extra_fields):
        """Create and return a superuser"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True')

        return self.create_user(email, name, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model using email as the unique identifier"""

    email = models.EmailField(unique=True, max_length=255)
    name = models.CharField(max_length=100)
    picture = models.URLField(max_length=500, blank=True, null=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name']

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.email


class UserActivityHistory(models.Model):
    """사용자 활동 히스토리"""

    class ActivityType(models.TextChoices):
        # Papers
        PAPER_SUMMARY_REQUESTED = 'paper_summary_requested', '논문 요약 요청'
        PAPER_SUMMARY_VIEWED = 'paper_summary_viewed', '논문 요약 조회'
        PAPER_VIEWED = 'paper_viewed', '논문 조회'
        PAPER_RECOMMENDED = 'paper_recommended', '논문 추천 조회'

        # Videos
        VIDEO_CREATED = 'video_created', '비디오 등록'
        VIDEO_TRANSCRIPT_REQUESTED = 'video_transcript_requested', '자막 추출 요청'
        VIDEO_SUMMARY_REQUESTED = 'video_summary_requested', '자막 요약 요청'
        VIDEO_SUMMARY_VIEWED = 'video_summary_viewed', '자막 요약 조회'

        # Documents
        DOCUMENT_UPLOADED = 'document_uploaded', '문서 업로드'
        DOCUMENT_SUMMARY_REQUESTED = 'document_summary_requested', '문서 요약 요청'
        DOCUMENT_SUMMARY_VIEWED = 'document_summary_viewed', '문서 요약 조회'

        # Recommendations
        RECOMMENDATION_SESSION = 'recommendation_session', '추천 세션'

        # Bookmarks & Reviews
        BOOKMARK_CREATED = 'bookmark_created', '북마크 생성'
        BOOKMARK_DELETED = 'bookmark_deleted', '북마크 삭제'
        REVIEW_CREATED = 'review_created', '리뷰 작성'
        REVIEW_UPDATED = 'review_updated', '리뷰 수정'
        REVIEW_DELETED = 'review_deleted', '리뷰 삭제'

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='activity_history',
        verbose_name='사용자'
    )
    activity_type = models.CharField(
        max_length=50,
        choices=ActivityType.choices,
        verbose_name='활동 유형'
    )

    # Generic Foreign Key로 다양한 모델과 연결
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='대상 모델'
    )
    object_id = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='대상 ID'
    )
    content_object = GenericForeignKey('content_type', 'object_id')

    # 추가 메타데이터 (JSON 형식)
    metadata = models.JSONField(
        default=dict,
        blank=True,
        verbose_name='메타데이터',
        help_text='추가 정보 (level, task_id 등)'
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')

    class Meta:
        db_table = 'user_activity_history'
        verbose_name = '사용자 활동 히스토리'
        verbose_name_plural = '사용자 활동 히스토리'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['activity_type', '-created_at']),
            models.Index(fields=['content_type', 'object_id']),
        ]

    def __str__(self):
        return f'{self.user.email} - {self.get_activity_type_display()} ({self.created_at})'
