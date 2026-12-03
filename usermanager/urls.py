from django.urls import path
from usermanager import views

app_name = 'user'


urlpatterns = [
    path(
        '',
        views.Home.as_view(),
        name='home',
    ),
    path(
        'profile/',
        views.UserProfile.as_view(),
        name='profile',
    ),
    path(
        'logout/',
        views.Logout.as_view(),
        name='logout',
    ),
    path(
        'register/',
        views.UserRegistration.as_view(),
        name='register',
    ),
    path(
        'login/',
        views.Login.as_view(),
        name='login',
    ),
]
