from django.urls import path
from catalogue import views

app_name = 'catalogue'

urlpatterns = [
    path(
        'material-catalogue/',
        views.MaterialCatalogue.as_view(),
        name='material_catalogue_dasboard',
    ),
    path(
        'production-process-catalogue/',
        views.ProductionProcessCatalogue.as_view(),
        name='production_process_catalogue_dasboard',
    ),
]
