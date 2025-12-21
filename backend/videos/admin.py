from django.contrib import admin
from .models import Video, VideoTranscript, TranscriptSummary


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    """YouTube 비디오 관리"""
    list_display = ['youtube_id', 'title', 'channel', 'duration', 'published_at', 'created_at']
    search_fields = ['youtube_id', 'title', 'channel']
    list_filter = ['published_at', 'created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(VideoTranscript)
class VideoTranscriptAdmin(admin.ModelAdmin):
    """비디오 자막 관리"""
    list_display = ['video', 'language', 'created_at']
    search_fields = ['video__title', 'video__youtube_id']
    list_filter = ['language', 'created_at']
    readonly_fields = ['created_at']


@admin.register(TranscriptSummary)
class TranscriptSummaryAdmin(admin.ModelAdmin):
    """자막 요약 관리"""
    list_display = ['transcript', 'level', 'created_at']
    search_fields = ['transcript__video__title', 'transcript__video__youtube_id']
    list_filter = ['level', 'created_at']
    readonly_fields = ['created_at', 'updated_at']
