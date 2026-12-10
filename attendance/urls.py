

from django.urls import path
from . import views

urlpatterns = [
    path('', views.attendance_list, name='attendance_list'),
    path('add/', views.add_attendance, name='add_attendance'),
    path('report/', views.attendance_report, name='attendance_report'),
    path('monthly-report/', views.monthly_attendance_report, name='monthly_attendance_report'),
    path('low-attendance/', views.low_attendance, name='low_attendance'),

    path('edit/<int:id>/', views.edit_attendance, name='edit_attendance'),
    path('delete/<int:id>/', views.delete_attendance, name='delete_attendance'),

    path('pdf/', views.attendance_pdf, name='attendance_pdf'),
    path('excel/', views.attendance_excel, name='attendance_excel'),
]