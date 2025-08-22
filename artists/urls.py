from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('gallery/', views.artwork_gallery, name='gallery'),
    path('artwork/<int:pk>/', views.artwork_detail, name='artwork_detail'),
    path('artist/<int:pk>/', views.artist_profile, name='artist_profile'),
    path('upload/', views.upload_artwork, name='upload_artwork'),
    path('register/', views.register, name='register'),
]
