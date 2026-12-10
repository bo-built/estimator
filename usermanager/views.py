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
        context = {
            'login_form': forms.LoginForm(),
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
