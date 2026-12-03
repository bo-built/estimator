from django.urls import path
from estimator import api as api_views


app_name = 'estimator_api'

urlpatterns = [
    path(
        'estimator/api/projects/',
        api_views.ProjectApi.as_view(),
        name='project_list',
    ),
    path(
        'estimator/api/project/<int:project_pk>/',
        api_views.ProjectApi.as_view(),
        name='project_detail',
    ),
    path(
        'estimator/api/project/<int:project_pk>/delete/',
        api_views.DeleteProjectApi.as_view(),
        name='delete_project',
    ),
]
