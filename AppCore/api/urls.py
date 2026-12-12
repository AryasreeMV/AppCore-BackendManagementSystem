from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from . import views

urlpatterns = [
    path('auth/register/', views.RegisterView.as_view()),
    path('auth/login/', views.LoginView.as_view()),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('auth/logout/', views.LogoutView.as_view()),
    path('profile/', views.ProfileView.as_view()),
    path('categories/', views.CategoryListView.as_view()),
    path('posts/', views.PostListView.as_view()),
    path('posts/<int:pk>/', views.PostDetailView.as_view()),
    path('banners/', views.BannerListView.as_view()),
    path('notifications/', views.NotificationListView.as_view()),
    path('notifications/<int:pk>/read/', views.NotificationReadView.as_view()),
]