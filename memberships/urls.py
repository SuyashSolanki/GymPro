
from django.urls import path
from . import views

urlpatterns = [
    path('', views.membership_list, name='membership_list'),
    path('add/', views.add_membership, name='add_membership'),
]
