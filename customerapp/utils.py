from functools import wraps
from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

from .models import Customer

SESSION_KEY = 'customer_id'


def get_logged_in_customer(request):
    customer_id = request.session.get(SESSION_KEY)
    if not customer_id:
        return None
    try:
        return Customer.objects.get(pk=customer_id)
    except Customer.DoesNotExist:
        request.session.pop(SESSION_KEY, None)
        return None


def login_customer(request, customer):
    request.session.cycle_key()
    request.session[SESSION_KEY] = customer.pk


def logout_customer(request):
    request.session.flush()


def customer_login_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        customer = get_logged_in_customer(request)
        if customer is None:
            messages.info(request, 'Please log in to access this page.')
            login_url = reverse('customerapp:login')
            query = urlencode({'next': request.get_full_path()})
            return redirect(f'{login_url}?{query}')
        request.customer = customer
        return view_func(request, *args, **kwargs)

    return wrapper
