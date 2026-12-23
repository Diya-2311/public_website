from django.contrib import messages
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import CustomerLoginForm, CustomerProfileForm, CustomerRegisterForm
from .models import Customer
from .utils import (
    customer_login_required,
    get_logged_in_customer,
    login_customer,
    logout_customer,
)


def register(request):
    if get_logged_in_customer(request) is not None:
        return redirect('customerapp:profile')

    if request.method == 'POST':
        form = CustomerRegisterForm(request.POST)
        if form.is_valid():
            customer = form.save()
            login_customer(request, customer)
            messages.success(request, f'Welcome to Service Hub, {customer.name}! Your account has been created.')
            return redirect('customerapp:profile')
    else:
        form = CustomerRegisterForm()

    return render(request, 'customerhtml/register.html', {'form': form})


def login_view(request):
    if get_logged_in_customer(request) is not None:
        return redirect('customerapp:profile')

    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.method == 'POST':
        form = CustomerLoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            customer = Customer.objects.filter(email__iexact=email).first()
            if customer is not None and customer.verify_password(password):
                login_customer(request, customer)
                messages.success(request, f'Welcome back, {customer.name}!')
                if next_url and url_has_allowed_host_and_scheme(
                    url=next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)
                return redirect('customerapp:profile')
            form.add_error(None, 'Invalid email address or password. Please try again.')
    else:
        form = CustomerLoginForm()

    return render(
        request,
        'customerhtml/login.html',
        {'form': form, 'next': next_url},
    )


def logout_view(request):
    if request.method == 'POST':
        logout_customer(request)
        messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@customer_login_required
def profile(request):
    customer = request.customer
    all_orders = customer.orders.all()
    recent_orders = all_orders[:5]
    active_count = all_orders.exclude(status__in=['Completed', 'Cancelled']).count()
    completed_count = all_orders.filter(status='Completed').count()

    return render(
        request,
        'customerhtml/profile.html',
        {
            'customer': customer,
            'recent_orders': recent_orders,
            'total_orders': all_orders.count(),
            'active_orders': active_count,
            'completed_orders': completed_count,
        },
    )


@customer_login_required
def customer_info(request):
    customer = request.customer

    if request.method == 'POST':
        form = CustomerProfileForm(request.POST, instance=customer)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your customer information has been updated.')
            return redirect('customerapp:info')
    else:
        form = CustomerProfileForm(instance=customer)

    return render(
        request,
        'customerhtml/info.html',
        {'customer': customer, 'form': form},
    )
