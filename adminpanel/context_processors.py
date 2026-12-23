from django.db.utils import OperationalError, ProgrammingError

from .models import WebsiteSetting


def site_settings(request):
    try:
        settings_obj = WebsiteSetting.objects.filter(pk=1).first()
    except (OperationalError, ProgrammingError):
        settings_obj = None

    return {
        'site_settings': settings_obj,
    }
