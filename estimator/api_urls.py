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
        'estimator/api/overview/',
        api_views.FinancialOverviewApi.as_view(),
        name='financial_overview',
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
    path(
        'estimator/api/project/<int:project_pk>/move/',
        api_views.ProjectStateAPI.as_view(),
        name='move_project_state',
    ),
    path(
        'estimator/api/project/<int:project_pk>/materials/',
        api_views.ProjectMaterialEstimateApi.as_view(),
        name='project_materials',
    ),
    path(
        'estimator/api/project/<int:project_pk>/materials/<int:item_pk>/',
        api_views.ProjectMaterialEstimateApi.as_view(),
        name='project_material_detail',
    ),
    path(
        'estimator/api/project/<int:project_pk>/production/',
        api_views.ProductionProcessApi.as_view(),
        name='project_production',
    ),
    path(
        'estimator/api/project/<int:project_pk>/production/<int:item_pk>/',
        api_views.ProductionProcessApi.as_view(),
        name='project_production_detail',
    ),
]
