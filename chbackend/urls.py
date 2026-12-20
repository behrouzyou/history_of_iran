from django.urls import path
from django.views.generic import TemplateView
from . import views

app_name = 'atlas'
urlpatterns = [
    path('', views.home, name='home'),
    path('places/', TemplateView.as_view(template_name='atlas/map.html'), name='map'),
    path('places/<int:pk>/', views.detail, name='detail'),
    path('periods/', views.periods, name='periods'),
    path('about/', TemplateView.as_view(template_name='atlas/about.html'), name='about'),
    path('api/places/', views.markers, name='markers'),
    path('api/places/<int:pk>/', views.api_detail, name='api-detail'),
]
