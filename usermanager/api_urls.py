from django.urls import path
from usermanager import api

app_name = 'userapi'

urlpatterns = [
    path(
        'api/user/',
        api.GetUser.as_view(),
        name='get_user',
    ),
    path(
        'api/user/update/',
        api.UpdateUser.as_view(),
        name='update_user',
    ),
    path(
        'api/user/update/password/',
        api.UpdateUserPassword.as_view(),
        name='update_password',
    ),
    path(
        'api/user/register/',
        api.RegisterUser.as_view(),
        name='register_user',
    ),
    path(
        'api/demouser/create',
        api.DemoUser.as_view(),
        name='create_demo_user'
    ),
]
