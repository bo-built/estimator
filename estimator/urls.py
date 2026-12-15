from django.urls import path
from estimator import views

app_name = 'estimator'

urlpatterns = [
    path(
        'performance/',
        views.PerformanceDashboard.as_view(),
        name='performance_dashboard'
    ),
    path(
        'projects/',
        views.ProjectLandingPage.as_view(),
        name='projects_landing_page'
    ),
    path(
        'projects/<int:project_pk>/',
        views.ProjectDetailPage.as_view(),
        name='project_detail_page'
    ),
]
