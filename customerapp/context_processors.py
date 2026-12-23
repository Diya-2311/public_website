from .utils import get_logged_in_customer


def customer_context(request):
    return {
        'current_customer': get_logged_in_customer(request),
    }
