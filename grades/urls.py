from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('manual/', views.manual_entry, name='manual_entry'),
    path('results/', views.results, name='results'),
    path('clear/', views.clear_data, name='clear_data'),
]