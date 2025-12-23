from django.contrib import admin
from .models import Category, Topic, Paper, PaperSummary, PaperReview, Bookmark


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['code', 'name', 'created_at']
    search_fields = ['code', 'name']
    ordering = ['code']


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'created_at']
    search_fields = ['name']
    ordering = ['name']


class PaperSummaryInline(admin.TabularInline):
    model = PaperSummary
    extra = 0
    fields = ['level', 'content']


@admin.register(Paper)
class PaperAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'category', 'published_at', 'created_at']
    list_filter = ['category', 'topics', 'published_at']
    search_fields = ['title', 'authors', 'summary']
    filter_horizontal = ['topics']
    date_hierarchy = 'published_at'
    ordering = ['-published_at']
    inlines = [PaperSummaryInline]

    fieldsets = (
        ('기본 정보', {
            'fields': ('title', 'authors', 'url')
        }),
        ('내용', {
            'fields': ('summary',)
        }),
        ('분류', {
            'fields': ('category', 'topics')
        }),
        ('날짜', {
            'fields': ('published_at',)
        }),
    )


@admin.register(PaperSummary)
class PaperSummaryAdmin(admin.ModelAdmin):
    list_display = ['paper', 'level', 'created_at']
    list_filter = ['level']
    search_fields = ['paper__title', 'content']
    ordering = ['-created_at']


@admin.register(PaperReview)
class PaperReviewAdmin(admin.ModelAdmin):
    list_display = ('paper', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('paper__title', 'user__email', 'content')
    ordering = ('-created_at',)


@admin.register(Bookmark)
class BookmarkAdmin(admin.ModelAdmin):
    list_display = ['user', 'paper', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__email', 'paper__title']
