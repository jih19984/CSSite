"""
사용자 활동 히스토리 유틸리티
"""

import logging
from typing import Optional, Dict, Any
from django.contrib.contenttypes.models import ContentType
from .models import UserActivityHistory, User

logger = logging.getLogger(__name__)


def log_user_activity(
    user: User,
    activity_type: str,
    content_object: Optional[Any] = None,
    metadata: Optional[Dict[str, Any]] = None
) -> UserActivityHistory:
    """
    사용자 활동을 히스토리에 기록

    Args:
        user: 사용자 객체
        activity_type: 활동 유형 (UserActivityHistory.ActivityType의 값)
        content_object: 관련 객체 (Paper, Video, Document 등)
        metadata: 추가 메타데이터 (level, task_id 등)

    Returns:
        UserActivityHistory: 생성된 히스토리 객체

    Examples:
        # 논문 요약 요청 기록
        log_user_activity(
            user=request.user,
            activity_type=UserActivityHistory.ActivityType.PAPER_SUMMARY_REQUESTED,
            content_object=paper,
            metadata={'level': 'basic', 'use_full_text': True}
        )

        # 비디오 등록 기록
        log_user_activity(
            user=request.user,
            activity_type=UserActivityHistory.ActivityType.VIDEO_CREATED,
            content_object=video,
            metadata={'youtube_id': video.youtube_id}
        )
    """
    try:
        content_type = None
        object_id = None

        if content_object is not None:
            content_type = ContentType.objects.get_for_model(content_object)
            object_id = content_object.pk

        history = UserActivityHistory.objects.create(
            user=user,
            activity_type=activity_type,
            content_type=content_type,
            object_id=object_id,
            metadata=metadata or {}
        )

        logger.debug(
            f"Activity logged: {user.email} - {activity_type} - "
            f"{content_object.__class__.__name__ if content_object else 'None'}:{object_id}"
        )

        return history

    except Exception as e:
        logger.error(f"Failed to log user activity: {str(e)}", exc_info=True)
        # 히스토리 기록 실패해도 메인 로직에 영향 없도록
        raise


def get_user_recent_activities(user: User, limit: int = 20) -> list:
    """
    사용자의 최근 활동 목록 조회

    Args:
        user: 사용자 객체
        limit: 조회할 최대 개수

    Returns:
        list: 최근 활동 히스토리 목록
    """
    from django.contrib.contenttypes.models import ContentType
    from django.db.models import Prefetch

    # content_type별로 관련 객체를 prefetch
    # 사이드바에 노출할 중요 활동 유형만 필터링
    # 사이드바에 노출할 중요 활동 유형만 필터링 (String Literals 사용)
    visible_types = [
        'recommendation_session',
        'paper_viewed',
        'bookmark_created',
        'review_created',
    ]
    
    # 디버깅: 필터링 전후 확인 확인 (필요시)
    # logger.debug(f"Filtering activities for user {user.id} with types: {visible_types}")

    activities = (
        UserActivityHistory.objects
        .filter(user=user, activity_type__in=visible_types)
        .select_related('content_type')
        .order_by('-created_at')[:limit]
    )

    # Generic relation이므로 prefetch_related로 content_object를 가져옴
    # 각 activity의 content_object에 접근할 때 추가 쿼리가 발생하지 않도록
    return list(activities)


def get_user_activity_stats(user: User, days: int = 30) -> Dict[str, int]:
    """
    사용자의 활동 통계

    Args:
        user: 사용자 객체
        days: 통계 기간 (일)

    Returns:
        dict: 활동 유형별 카운트
    """
    from django.utils import timezone
    from datetime import timedelta
    from django.db.models import Count

    start_date = timezone.now() - timedelta(days=days)

    stats = (
        UserActivityHistory.objects
        .filter(user=user, created_at__gte=start_date)
        .values('activity_type')
        .annotate(count=Count('id'))
    )

    return {item['activity_type']: item['count'] for item in stats}