from django.urls import path
from . import views

app_name = 'detection'

urlpatterns = [
    path('', views.home, name='home'),
    path('analyze/', views.analyze_profile, name='analyze_profile'),
    path('result/<int:analysis_id>/', views.analysis_result, name='result'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('about/', views.about, name='about'),
    path('api/analyze/', views.api_analyze_profile, name='api_analyze'),
]
