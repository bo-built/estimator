from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth import login, logout
from django.http import HttpResponse
from django.shortcuts import redirect
from django.template import loader
from django.views.generic import TemplateView
from django.views import View
from django.utils import timezone
from django.urls import reverse

from usermanager import forms
from usermanager import services


class ProtectedView(LoginRequiredMixin, TemplateView):
    ''' Mixin for pages that require an authenticated user
    '''
    template_name = 'protected_dashboard.html'
    login_url = '/login/'

    def dispatch(self, request, *args, **kwargs):
        user = request.user

        if user.appuser.is_demo and (
            not user.appuser.expiration or user.appuser.expiration <= timezone.now()
        ):
            logout(request)
            services.delete_user(user)
            return redirect(self.login_url)

        return super().dispatch(request, *args, **kwargs)


class Home(View):
    def get(self, request):
        template = loader.get_template('home.html')
        features = {
            'Reusable Catalogues': (
                'Create and maintain catalogues of materials and '
                'production processes, and set default costs and pricing '
                'multipliers.'
            ),
            'Flexible Project Estimates': (
                'Add catalogue items to projects, override '
                'default costs and pricing for individual jobs, or create '
                'one-off items specific to a project.'
            ),
            'Automated Calculations': (
                'Calculate estimated costs, recommended charges, '
                'and projected profit based on material quantities, '
                'production hours, and pricing rules.'
            ),
            'Actual Cost and Revenue Tracking': (
                'Record actual material usage, production hours, and invoiced '
                'amounts. Get real-time feedback on actual costs and  '
                'profitibility as actual quantities are entered.'
            ),
            'Project-level Estimating Analysis': (
                'Compare estimated and actual costs for individual projects, '
                'with separate assessments of overall, material, and '
                'production labor estimating accuracy.'
            ),
            'Aggregate Estimating Performance': (
                'Evaluate estimating accuracy across completed projects, '
                'identify patterns of overestimation and underestimation, '
                'and compare aggregate estimated and actual material costs '
                'and production hours.'
            ),
            'Financial Performance Reporting': (
                'Review revenue, realized costs, profitability, and profit '
                'margins across completed projects.'
            ),
        }

        planned_features = {
            'Catalogue Categories': (
                'Organize your material and labor process catalogues by '
                'category and track where under/over estimations are ocurring '
                'most frequently.'
            ),
            'Organization Accounts': (
                'Create an accoutn for your organization/business so that '
                'you can collaborate on estimates.'
            ),
        }
        context = {
            'login_form': forms.LoginForm(),
            'features': features,
            'planned_features': planned_features,
        }
        return HttpResponse(template.render(context, request))


class Logout(View):
    def get(self, request):
        if request.user.is_authenticated:
            logout(request)
        return redirect('user:home')


class Login(View):
    def get(self, request):
        template = loader.get_template('usermanager/login.html')
        form = forms.LoginForm()
        context = {
            'form': form,
            'breadcrumbs': [
                {'name': 'Home', 'url': '/'},
                {'name': 'Login', 'url': reverse('user:login')},
            ]
        }
        return HttpResponse(template.render(context, request))

    def post(self, request):
        template = loader.get_template('usermanager/login.html')
        error = None
        user = services.find_user_by_email(request.POST.get('email'))
        if user:
            password_check = user.check_password(request.POST.get('password'))
            if password_check:
                login(request, user)
                return redirect('estimator:projects_landing_page')
            else:
                error = 'Password is incorrect'
        else:
            error = 'Could not find a user account with that email'
        form = forms.LoginForm(request.POST)
        context = {
            'form': form,
            'error': error,
            'breadcrumbs': [
                {'name': 'Home', 'url': '/'},
                {'name': 'Login', 'url': reverse('user:login')},
            ]
        }
        return HttpResponse(template.render(context, request))


class UserRegistration(View):
    def get(self, request):
        template = loader.get_template('usermanager/register.html')
        if settings.APP_USER_SETTINGS['use_username']:
            form = forms.RegistrationUsernameForm()
        else:
            form = forms.RegistrationEmailForm()
        password_form = forms.ConfirmPasswordForm()
        context = {
            'form': form,
            'password_form': password_form,
            'breadcrumbs': [
                {'name': 'Home', 'url': '/'},
                {'name': 'Create Account', 'url': reverse('user:register')},
            ]
        }
        return HttpResponse(template.render(context, request))


class UserProfile(ProtectedView):
    def get(self, request):
        template = loader.get_template('usermanager/profile.html')
        if settings.APP_USER_SETTINGS['use_username']:
            form = forms.RegistrationUsernameForm()
        else:
            form = forms.RegistrationEmailForm()
        change_password_form = forms.ChangePasswordForm()
        context = {
            'user': request.user,
            'form': form,
            'change_password_form': change_password_form,
            'breadcrumbs': [
                {'name': 'Home', 'url': '/'},
                {'name': 'Profile', 'url': reverse('user:profile')},
            ]
        }
        return HttpResponse(template.render(context, request))
