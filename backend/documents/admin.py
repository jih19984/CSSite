from django.contrib import admin
from .models import Document, DocumentSummary


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'file_name', 'created_at']
    search_fields = ['title', 'file_name']
    list_filter = ['created_at']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(DocumentSummary)
class DocumentSummaryAdmin(admin.ModelAdmin):
    list_display = ['id', 'document', 'level', 'created_at']
    list_filter = ['level', 'created_at']
    search_fields = ['document__title', 'content']
    readonly_fields = ['created_at', 'updated_at']
