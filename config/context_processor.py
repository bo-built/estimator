from django.conf import settings


def export_settings(request):
    return {
        "BOOTSTRAP_THEME": settings.BOOTSTRAP_THEME,
        "DEBUG": settings.DEBUG,
    }
