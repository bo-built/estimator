# Override base settings here for development environment
import os
from settings import *


DEBUG = True
APP_USER_SETTINGS['strict_password_enforcement'] = False
APP_USER_SETTINGS['use_username'] = False

# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

SECRET_KEY = 'generateme'
