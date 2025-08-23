from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from artists.views import CustomLogoutView, custom_login

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('artists.urls')),
    path('accounts/login/', custom_login, name='login'),  # Custom login view
    path('accounts/', include('django.contrib.auth.urls')),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
