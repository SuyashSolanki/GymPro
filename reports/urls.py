from django.urls import path
from . import views

urlpatterns = [
    path('', views.reports, name='reports'),
    path('download-pdf/', views.download_report, name='download_report'),
]