from django.contrib import admin
from django.urls import path, include

from usermanager.views import Home

urlpatterns = [
    path('admin/', admin.site.urls),
    path(
        '',
        Home.as_view(),
        name='home',
    ),
    path('', include('usermanager.urls')),
    path('', include('usermanager.api_urls')),
    path('', include('catalogue.urls')),
    path('', include('catalogue.api_urls')),
    path('', include('estimator.urls')),
    path('', include('estimator.api_urls')),
]
