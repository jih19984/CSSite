from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    # JWT 인증
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # 사용자 프로필
    path('me/', views.me_view, name='me'),

    # 사용자 활동 히스토리
    path('activity-history/', views.activity_history_view, name='activity_history'),
    path('activity-history/<int:pk>/', views.activity_history_detail, name='activity_history_detail'),
    path('activity-stats/', views.activity_stats_view, name='activity_stats'),

    # Google OAuth
    path('google/', views.google_auth_view, name='google_auth'),

    # 나의 리뷰
    path('my-reviews/', views.my_reviews_view, name='my_reviews'),
]
