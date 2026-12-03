from django.conf import settings
from django import forms


class CustomTableForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.template_name_table = 'forms/form_table.html'


class LoginForm(CustomTableForm):
    email = forms.EmailField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'off',
            'required': True,
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your password',
            'autocomplete': 'off',
            'required': True,
        })
    )


class RegistrationEmailForm(CustomTableForm):
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name',
            'autocomplete': 'off',
            'required': True,
            'x-model': 'profileData.first_name',
        })
    )

    last_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name',
            'autocomplete': 'off',
            'required': True,
            'x-model': 'profileData.last_name',
        })
    )

    email = forms.EmailField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'off',
            'required': True,
            'x-model': 'profileData.email',
        })
    )


class RegistrationUsernameForm(CustomTableForm):
    first_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your first name',
            'autocomplete': 'off',
            'required': True,
            'x-model': 'profileData.first_name',
        })
    )

    last_name = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your last name',
            'autocomplete': 'off',
            'required': True,
            'x-model': 'profileData.last_name',
        })
    )

    email = forms.EmailField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
            'autocomplete': 'off',
            'required': True,
            'x-model': 'profileData.email',
        })
    )

    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your username - this is how you will be seen by others',
            'autocomplete': 'off',
            'required': True,
            'x-model': 'profileData.username',
        })
    )


class ConfirmPasswordForm(CustomTableForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter a password',
            'autocomplete': 'off',
            'minlength': settings.APP_USER_SETTINGS['password_min_length'],
            'maxlength': 75,
            'required': True,
            'x-model': 'profileData.password',
        })
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your password',
            'autocomplete': 'off',
            'minlength': settings.APP_USER_SETTINGS['password_min_length'],
            'maxlength': 75,
            'required': True,
            'x-model': 'profileData.confirm_password',
        })
    )


class ChangePasswordForm(CustomTableForm):
    new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter a new password',
            'autocomplete': 'off',
            'minlength': settings.APP_USER_SETTINGS['password_min_length'],
            'maxlength': 75,
            'required': True,
            'x-model': 'passwordData.new_password',
        })
    )

    confirm_new_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm your new password',
            'autocomplete': 'off',
            'minlength': settings.APP_USER_SETTINGS['password_min_length'],
            'maxlength': 75,
            'required': True,
            'x-model': 'passwordData.confirm_new_password',
        })
    )

    current_password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your current password',
            'autocomplete': 'off',
            'minlength': settings.APP_USER_SETTINGS['password_min_length'],
            'maxlength': 75,
            'required': True,
            'x-model': 'passwordData.current_password',
        })
    )
