from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('usermanager.urls')),
    path('', include('usermanager.api_urls')),
]
