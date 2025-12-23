from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserActivityHistory


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """User 모델 관리자"""

    list_display = ['email', 'name', 'is_active', 'is_staff', 'created_at']
    list_filter = ['is_active', 'is_staff', 'created_at']
    search_fields = ['email', 'name']
    ordering = ['-created_at']

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('개인정보', {'fields': ('name', 'picture')}),
        ('권한', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('중요한 날짜', {'fields': ('last_login', 'created_at', 'updated_at')}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'password1', 'password2'),
        }),
    )

    readonly_fields = ['created_at', 'updated_at', 'last_login']


@admin.register(UserActivityHistory)
class UserActivityHistoryAdmin(admin.ModelAdmin):
    """사용자 활동 히스토리 관리자"""

    list_display = ['user', 'activity_type', 'content_type', 'object_id', 'created_at']
    list_filter = ['activity_type', 'created_at', 'content_type']
    search_fields = ['user__email', 'user__name']
    ordering = ['-created_at']
    readonly_fields = ['user', 'activity_type', 'content_type', 'object_id', 'metadata', 'created_at']

    def has_add_permission(self, request):
        """활동 히스토리는 자동 생성되므로 수동 추가 불가"""
        return False

    def has_change_permission(self, request, obj=None):
        """활동 히스토리는 수정 불가"""
        return False
