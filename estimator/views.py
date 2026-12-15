from django.http import HttpResponse
from django.template import loader
from django.shortcuts import get_object_or_404
from django.urls import reverse
from usermanager.views import ProtectedView

from estimator import forms


class ProjectLandingPage(ProtectedView):
    def get(self, request):
        template = loader.get_template('estimator/project_list/project_list.html')
        breadcrumbs = [
            {
                'link': reverse('home'),
                'name': 'Home'
            },
            {
                'link': reverse('estimator:projects_landing_page'),
                'name': 'Projects'
            },
        ]
        context = {
            'fetch_url': reverse('estimator_api:project_list'),
            'breadcrumbs': breadcrumbs,
            'new_project_form': forms.ProjectInitForm(x_model='newProject'),
        }
        return HttpResponse(template.render(context, request))


class ProjectDetailPage(ProtectedView):
    def get(self, request, project_pk):
        template = loader.get_template('estimator/project_detail/project_detail.html')

        project = get_object_or_404(
            request.user.project_set,
            pk=project_pk
        )

        breadcrumbs = [
            {
                'link': reverse('home'),
                'name': 'Home'
            },
            {
                'link': reverse('estimator:projects_landing_page'),
                'name': 'Projects'
            },
            {
                'link': reverse('estimator:project_detail_page', kwargs={'project_pk': project.pk}),
                'name': project.project_name
            },
        ]

        context = {
            'project': project,
            'edit_form': forms.ProjectEditForm(x_model='editDraft'),
            'one_off_material_form': forms.OneOffItemForm(x_model='oneOffItem'),
            'fetch_url': project.api_url,
            'material_api_url': reverse('catalogue_api:material_catalogue'),
            'production_process_api_url': reverse('catalogue_api:work_catalogue'),
            'breadcrumbs': breadcrumbs,
            'edit_item_form': forms.EstimateItemForm(x_model='estimateItemDraft'),
        }
        return HttpResponse(template.render(context, request))


class PerformanceDashboard(ProtectedView):
    def get(self, request):
        template = loader.get_template(
            'estimator/performance_dashboard/performance_dashboard.html')

        breadcrumbs = [
            {
                'link': reverse('home'),
                'name': 'Home'
            },
            {
                'link': reverse('estimator:performance_dashboard'),
                'name': 'Dashboard'
            },
        ]

        context = {
            'breadcrumbs': breadcrumbs,
            'fetch_url': reverse('estimator_api:financial_overview')
        }
        return HttpResponse(template.render(context, request))
