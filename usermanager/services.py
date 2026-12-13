import secrets
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.models import User
from django.db import transaction
from django.conf import settings

from usermanager.models import AppUser
from catalogue.services import (
    preload_materials_catalogue,
    preload_production_process_catalogue,
    generate_misc_categories_for_user,
)
from estimator.services import preload_demo_projects


def email_is_unique(email, exclude_user=None) -> bool:
    queryset = AppUser.objects.filter(indexed_email=email.strip().lower())
    if exclude_user:
        queryset = queryset.exclude(user=exclude_user)
    return not queryset.exists()


def username_is_unique(username, exclude_user=None) -> bool:
    queryset = AppUser.objects.filter(indexed_username=username.strip().lower())
    if exclude_user:
        queryset = queryset.exclude(user=exclude_user)
    return not queryset.exists()


def validate_password_strength(password) -> list[str]:
    errors = []
    min_length = settings.APP_USER_SETTINGS['password_min_length']

    # these requirements are always enforced:
    if len(password) < min_length:
        errors.append('at least {} characters'.format(min_length))
    if any(c.isspace() for c in password):
        errors.append('no spaces')

    # these requirements are conditional on settings
    if settings.APP_USER_SETTINGS['strict_password_enforcement']:
        if not any(c.isupper() for c in password):
            errors.append('at least one uppercase letter')
        if not any(c.islower() for c in password):
            errors.append('at least one lowercase letter')
        if not any(c.isdigit() for c in password):
            errors.append('at least one number')
        if not any(not c.isalnum() and not c.isspace() for c in password):
            errors.append('at least one special character')
    return errors


@transaction.atomic
def create_user_with_email(*, first_name, last_name, email, password) -> User:
    user = User.objects.create_user(
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        email=email.strip(),
        username=email.strip(),
        password=password,
    )

    AppUser.objects.create(
        user=user,
        indexed_email=user.email.lower(),
        indexed_username=user.email.lower(),
    )

    return user


@transaction.atomic
def create_user_with_username(*, first_name, last_name, email, username, password) -> User:
    user = User.objects.create_user(
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        email=email.strip(),
        username=username.strip(),
        password=password,
    )

    AppUser.objects.create(
        user=user,
        indexed_email=user.email.lower(),
        indexed_username=user.username.lower(),
    )

    return user


@transaction.atomic
def quick_create_superuser(*, email, password) -> User:
    user = User.objects.create_superuser(
        email=email.strip(),
        username=email.strip(),
        password=password,
    )

    AppUser.objects.create(
        user=user,
        indexed_email=user.email.lower(),
        indexed_username=user.email.lower(),
    )

    return user


@transaction.atomic
def quick_create_user(*, email, password) -> User:
    user = User.objects.create_user(
        email=email.strip(),
        username=email.strip(),
        password=password,
    )

    AppUser.objects.create(
        user=user,
        indexed_email=user.email.lower(),
        indexed_username=user.email.lower(),
    )

    return user


def find_user_by_username(username) -> User:
    appuser = AppUser.objects.filter(
        indexed_username=username.strip().lower()
    ).select_related('user').first()

    return appuser.user if appuser else None


def find_user_by_email(email) -> User:
    appuser = AppUser.objects.filter(
        indexed_email=email.strip().lower()
    ).select_related('user').first()

    return appuser.user if appuser else None


@transaction.atomic
def update_user(user, **kwargs):
    for attr, value in kwargs.items():
        setattr(user, attr, value)
    user.save()


def generate_unique_demo_username_and_email():
    COLORS = [
        "amber", "azure", "bronze", "cobalt", "coral", "crimson",
        "emerald", "golden", "indigo", "ivory", "jade", "magenta",
        "olive", "onyx", "scarlet", "silver", "teal", "violet",
    ]

    ANIMALS = [
        "badger", "bear", "bison", "bobcat", "cheetah", "condor",
        "coyote", "eagle", "falcon", "fox", "heron", "jaguar",
        "lynx", "osprey", "otter", "panther", "raven", "wolf",
    ]

    color = secrets.choice(COLORS)
    animal = secrets.choice(ANIMALS)
    username_base = f"{color}-{animal}"

    username_postfix_number = 6487
    username_is_verified_unique = False
    while not username_is_verified_unique:
        username = f"{username_base}-{username_postfix_number + 1}"
        existing_count = AppUser.objects.filter(
                indexed_username=username
        ).count()
        if existing_count == 0:
            username_is_verified_unique = True
        username_postfix_number += 1

    email = f"{username}@app.demo"
    return (username, email)


@transaction.atomic
def generate_demo_user():
    (username, email) = generate_unique_demo_username_and_email()
    expires_at = timezone.now() + timedelta(hours=73)
    user = User.objects.create_user(
        email=email,
        username=username,
    )

    AppUser.objects.create(
        user=user,
        indexed_email=user.email.lower(),
        indexed_username=user.email.lower(),
        is_demo=True,
        expiration=expires_at
    )

    preload_production_process_catalogue(user=user, flush=False, replace=False)
    preload_materials_catalogue(user=user, flush=False, replace=False)
    generate_misc_categories_for_user(user=user)
    preload_demo_projects(user=user)
    return user


@transaction.atomic
def delete_user(user):
    user.delete()


def scrub_demo_users(force_all=False):
    users = User.objects.filter(appuser__is_demo=True)

    if not force_all:
        users = users.filter(appuser__expiration__lt=timezone.now())

    total_deleted, deleted_by_model = users.delete()

    return deleted_by_model.get(User._meta.label, 0)
