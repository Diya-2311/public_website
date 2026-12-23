from functools import wraps
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from contactapp.models import ContactEnquiry, ENQUIRY_STATUS_CHOICES
from customerapp.models import Customer
from orderapp.models import Order, STATUS_CHOICES
from paymentapp.models import Payment, PAYMENT_METHOD_CHOICES, PAYMENT_STATUS_CHOICES

from .forms import ServiceForm, StaffLoginForm, WebsiteSettingForm
from .models import Service, WebsiteSetting


def staff_required(view_func):
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated or not (request.user.is_staff or request.user.is_superuser):
            messages.info(request, 'Please sign in with an administrator account to access the dashboard.')
            login_url = reverse('adminpanel:login')
            query = urlencode({'next': request.get_full_path()})
            return redirect(f'{login_url}?{query}')
        return view_func(request, *args, **kwargs)

    return wrapper


def login_view(request):
    if request.user.is_authenticated and (request.user.is_staff or request.user.is_superuser):
        return redirect('adminpanel:overview')

    next_url = request.POST.get('next') or request.GET.get('next') or ''

    if request.method == 'POST':
        form = StaffLoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is not None and (user.is_staff or user.is_superuser):
                login(request, user)
                messages.success(request, f'Welcome to the admin dashboard, {user.username}.')
                if next_url and url_has_allowed_host_and_scheme(
                    url=next_url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                ):
                    return redirect(next_url)
                return redirect('adminpanel:overview')
            form.add_error(None, 'Invalid credentials or this account does not have admin access.')
    else:
        form = StaffLoginForm()

    return render(
        request,
        'adminpanelhtml/login.html',
        {'form': form, 'next': next_url},
    )


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'You have been signed out of the admin dashboard.')
    return redirect('adminpanel:login')


@staff_required
def overview(request):
    total_customers = Customer.objects.count()
    total_orders = Order.objects.count()
    active_orders = Order.objects.exclude(status__in=['Completed', 'Cancelled']).count()
    total_services = Service.objects.filter(is_active=True).count()
    paid_revenue = Payment.objects.filter(status='Paid').aggregate(total=Sum('amount'))['total'] or 0
    pending_payments = Payment.objects.filter(status='Pending').count()
    new_enquiries = ContactEnquiry.objects.filter(status='New').count()

    recent_orders = Order.objects.select_related('customer').all()[:6]
    recent_enquiries = ContactEnquiry.objects.all()[:5]

    return render(
        request,
        'adminpanelhtml/dashboard.html',
        {
            'active_nav': 'overview',
            'total_customers': total_customers,
            'total_orders': total_orders,
            'active_orders': active_orders,
            'total_services': total_services,
            'paid_revenue': paid_revenue,
            'pending_payments': pending_payments,
            'new_enquiries': new_enquiries,
            'recent_orders': recent_orders,
            'recent_enquiries': recent_enquiries,
        },
    )


@staff_required
def customer_list(request):
    query = request.GET.get('q', '').strip()
    customers = Customer.objects.all()
    if query:
        customers = customers.filter(
            Q(name__icontains=query) | Q(email__icontains=query) | Q(contact_number__icontains=query)
        )

    return render(
        request,
        'adminpanelhtml/customers.html',
        {
            'active_nav': 'customers',
            'customers': customers,
            'query': query,
        },
    )


@staff_required
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    orders = customer.orders.all()
    payments = customer.payments.select_related('order').all()
    return render(
        request,
        'adminpanelhtml/customer_detail.html',
        {
            'active_nav': 'customers',
            'customer_obj': customer,
            'orders': orders,
            'payments': payments,
        },
    )


@staff_required
def order_list(request):
    status_filter = request.GET.get('status', 'all')
    query = request.GET.get('q', '').strip()
    orders = Order.objects.select_related('customer').all()

    valid_statuses = {choice[0] for choice in STATUS_CHOICES}
    if status_filter in valid_statuses:
        orders = orders.filter(status=status_filter)
    else:
        status_filter = 'all'

    if query:
        orders = orders.filter(
            Q(order_number__icontains=query)
            | Q(service_name__icontains=query)
            | Q(customer__name__icontains=query)
            | Q(customer__email__icontains=query)
        )

    return render(
        request,
        'adminpanelhtml/orders.html',
        {
            'active_nav': 'orders',
            'orders': orders,
            'status_filter': status_filter,
            'status_choices': STATUS_CHOICES,
            'query': query,
        },
    )


@staff_required
def order_detail(request, order_number):
    order = get_object_or_404(
        Order.objects.select_related('customer'),
        order_number__iexact=order_number,
    )

    if request.method == 'POST':
        new_status = request.POST.get('status', '')
        valid_statuses = {choice[0] for choice in STATUS_CHOICES}
        if new_status in valid_statuses:
            order.status = new_status
            order.save(update_fields=['status', 'updated_at'])
            messages.success(request, f'Order {order.order_number} status updated to {new_status}.')
            return redirect('adminpanel:order_detail', order_number=order.order_number)

    payments = order.payments.all()
    return render(
        request,
        'adminpanelhtml/order_detail.html',
        {
            'active_nav': 'orders',
            'order': order,
            'payments': payments,
            'status_choices': STATUS_CHOICES,
        },
    )


@staff_required
def service_list(request):
    services = Service.objects.all()
    return render(
        request,
        'adminpanelhtml/services.html',
        {
            'active_nav': 'services',
            'services': services,
        },
    )


@staff_required
def service_create(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST)
        if form.is_valid():
            service = form.save()
            messages.success(request, f'Service "{service.name}" has been added.')
            return redirect('adminpanel:service_list')
    else:
        form = ServiceForm()

    return render(
        request,
        'adminpanelhtml/service_form.html',
        {
            'active_nav': 'services',
            'form': form,
            'is_edit': False,
        },
    )


@staff_required
def service_edit(request, pk):
    service = get_object_or_404(Service, pk=pk)
    if request.method == 'POST':
        form = ServiceForm(request.POST, instance=service)
        if form.is_valid():
            service = form.save()
            messages.success(request, f'Service "{service.name}" has been updated.')
            return redirect('adminpanel:service_list')
    else:
        form = ServiceForm(instance=service)

    return render(
        request,
        'adminpanelhtml/service_form.html',
        {
            'active_nav': 'services',
            'form': form,
            'service': service,
            'is_edit': True,
        },
    )


@staff_required
def payment_list(request):
    if request.method == 'POST':
        payment_id = request.POST.get('payment_id')
        new_status = request.POST.get('status', '')
        new_method = request.POST.get('method', '')
        payment = get_object_or_404(Payment, pk=payment_id)

        valid_statuses = {choice[0] for choice in PAYMENT_STATUS_CHOICES}
        valid_methods = {choice[0] for choice in PAYMENT_METHOD_CHOICES}
        updated_fields = []

        if new_status in valid_statuses:
            payment.status = new_status
            updated_fields.append('status')
            if new_status == 'Paid' and payment.paid_at is None:
                payment.paid_at = timezone.now()
                updated_fields.append('paid_at')
        if new_method in valid_methods:
            payment.method = new_method
            updated_fields.append('method')

        if updated_fields:
            updated_fields.append('updated_at')
            payment.save(update_fields=updated_fields)
            messages.success(request, f'Payment {payment.transaction_id} updated.')
        return redirect('adminpanel:payment_list')

    status_filter = request.GET.get('status', 'all')
    payments = Payment.objects.select_related('order', 'customer').all()
    valid_statuses = {choice[0] for choice in PAYMENT_STATUS_CHOICES}
    if status_filter in valid_statuses:
        payments = payments.filter(status=status_filter)
    else:
        status_filter = 'all'

    paid_total = Payment.objects.filter(status='Paid').aggregate(total=Sum('amount'))['total'] or 0
    pending_total = Payment.objects.filter(status='Pending').aggregate(total=Sum('amount'))['total'] or 0

    return render(
        request,
        'adminpanelhtml/payments.html',
        {
            'active_nav': 'payments',
            'payments': payments,
            'status_filter': status_filter,
            'status_choices': PAYMENT_STATUS_CHOICES,
            'method_choices': PAYMENT_METHOD_CHOICES,
            'paid_total': paid_total,
            'pending_total': pending_total,
        },
    )


@staff_required
def enquiry_list(request):
    status_filter = request.GET.get('status', 'all')
    enquiries = ContactEnquiry.objects.all()
    valid_statuses = {choice[0] for choice in ENQUIRY_STATUS_CHOICES}
    if status_filter in valid_statuses:
        enquiries = enquiries.filter(status=status_filter)
    else:
        status_filter = 'all'

    return render(
        request,
        'adminpanelhtml/enquiries.html',
        {
            'active_nav': 'enquiries',
            'enquiries': enquiries,
            'status_filter': status_filter,
            'status_choices': ENQUIRY_STATUS_CHOICES,
        },
    )


@staff_required
def enquiry_detail(request, pk):
    enquiry = get_object_or_404(ContactEnquiry, pk=pk)

    if request.method == 'POST':
        new_status = request.POST.get('status', '')
        admin_notes = request.POST.get('admin_notes', '').strip()
        valid_statuses = {choice[0] for choice in ENQUIRY_STATUS_CHOICES}
        if new_status in valid_statuses:
            enquiry.status = new_status
        enquiry.admin_notes = admin_notes
        enquiry.save(update_fields=['status', 'admin_notes', 'updated_at'])
        messages.success(request, f'Enquiry from {enquiry.name} updated.')
        return redirect('adminpanel:enquiry_detail', pk=enquiry.pk)

    return render(
        request,
        'adminpanelhtml/enquiry_detail.html',
        {
            'active_nav': 'enquiries',
            'enquiry': enquiry,
            'status_choices': ENQUIRY_STATUS_CHOICES,
        },
    )


@staff_required
def website_settings(request):
    settings_obj = WebsiteSetting.get_solo()

    if request.method == 'POST':
        form = WebsiteSettingForm(request.POST, instance=settings_obj)
        if form.is_valid():
            form.save()
            messages.success(request, 'Website information has been saved.')
            return redirect('adminpanel:website_settings')
    else:
        form = WebsiteSettingForm(instance=settings_obj)

    return render(
        request,
        'adminpanelhtml/settings.html',
        {
            'active_nav': 'settings',
            'form': form,
        },
    )
