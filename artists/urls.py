from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('gallery/', views.artwork_gallery, name='gallery'),
    path('artwork/<int:pk>/', views.artwork_detail, name='artwork_detail'),
    path('artwork/<int:pk>/edit/', views.edit_artwork, name='edit_artwork'),
    path('artwork/<int:pk>/delete/', views.delete_artwork, name='delete_artwork'),
    path('artist/<int:pk>/', views.artist_profile, name='artist_profile'),
    path('upload/', views.upload_artwork, name='upload_artwork'),
    path('register/', views.register, name='register'),
    path('art-creator/', views.art_creator, name='art_creator'),
    path('discover/', views.discover_art, name='discover'),
    path('profile/', views.profile, name='profile'),
    path('my-artworks/', views.my_artworks, name='my_artworks'),
    path('save-canvas-art/', views.save_canvas_art, name='save_canvas_art'),
]
