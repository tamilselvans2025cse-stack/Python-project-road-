from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard_home, name='dashboard_home'),
    path('upload-csv/', views.upload_csv, name='upload_csv'),
]
