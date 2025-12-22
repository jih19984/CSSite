"""
Django 프로젝트 초기화

Celery 앱을 자동으로 로드합니다.
"""

from .celery import app as celery_app

__all__ = ('celery_app',)
