"""
URL patterns for core app API endpoints.
"""
from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('auth/register/', views.register, name='register'),
    path('auth/login/', views.login, name='login'),
    path('auth/logout/', views.logout, name='logout'),
    path('auth/user/', views.current_user, name='current_user'),
    
    # CSV Upload
    path('upload/', views.upload_csv, name='upload_csv'),
    
    # Sessions and Data
    path('history/', views.get_history, name='get_history'),
    path('session/<int:session_id>/', views.get_session_detail, name='session_detail'),
    path('summary/<int:session_id>/', views.get_summary, name='get_summary'),
    
    # Reports
    path('report/<int:session_id>/', views.generate_report, name='generate_report'),
    
    # Management
    path('session/<int:session_id>/delete/', views.delete_session, name='delete_session'),
]
