"""
URL configuration for config project.
"""
from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

schema_view = get_schema_view(
    openapi.Info(
        title="CS Site API",
        default_version='v1',
        description="논문 추천 시스템 API 문서",
        contact=openapi.Contact(email="contact@cssite.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=[permissions.AllowAny],
)

urlpatterns = [
    path('admin/', admin.site.urls),

    # API 문서
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),

    # API 엔드포인트
    path('api/auth/', include('users.urls')),
    path('api/papers/', include('papers.urls')),
    path('api/videos/', include('videos.urls')),
    path('api/documents/', include('documents.urls')),
]
