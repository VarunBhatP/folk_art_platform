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
    path('export-compliance/', views.export_compliance, name='export_compliance'),
    path('save-canvas-art/', views.save_canvas_art, name='save_canvas_art'),
    
    # Cart URLs
    path('cart/', views.view_cart, name='view_cart'),
    path('add-to-cart/<int:artwork_id>/', views.add_to_cart, name='add_to_cart'),
    path('remove-from-cart/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('update-cart/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('checkout/', views.checkout, name='checkout'),
    path('process-payment/', views.process_payment, name='process_payment'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),
    path('my-orders/', views.my_orders, name='my_orders'),

]
