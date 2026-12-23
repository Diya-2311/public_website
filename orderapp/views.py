import json

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from customerapp.utils import customer_login_required, get_logged_in_customer
from paymentapp.models import Payment
from .forms import PlaceOrderForm, TrackOrderForm
from .models import Order, SERVICE_PRICES


@customer_login_required
def place_order(request):
    customer = request.customer

    if request.method == 'POST':
        form = PlaceOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = customer
            order.estimated_price = SERVICE_PRICES.get(order.service_name, order.estimated_price)
            order.save()
            Payment.objects.create(
                order=order,
                customer=customer,
                amount=order.estimated_price,
                method='Pending Selection',
                status='Pending',
                notes='Auto-created placeholder payment record. Gateway not yet integrated.',
            )
            messages.success(
                request,
                f'Order {order.order_number} has been placed! We will confirm your slot shortly.',
            )
            return redirect('orderapp:order_detail', order_number=order.order_number)
    else:
        initial = {
            'contact_number': customer.contact_number,
            'service_address': customer.address,
        }
        requested_service = request.GET.get('service', '').strip()
        if requested_service in SERVICE_PRICES:
            initial['service_name'] = requested_service
        form = PlaceOrderForm(initial=initial)

    service_prices_json = json.dumps({k: str(v) for k, v in SERVICE_PRICES.items()})

    return render(
        request,
        'orderhtml/place_order.html',
        {
            'form': form,
            'customer': customer,
            'service_prices': SERVICE_PRICES,
            'service_prices_json': service_prices_json,
        },
    )


@customer_login_required
def order_list(request):
    customer = request.customer
    status_filter = request.GET.get('status', 'all').lower()
    orders = customer.orders.all()

    if status_filter == 'active':
        orders = orders.exclude(status__in=['Completed', 'Cancelled'])
    elif status_filter == 'completed':
        orders = orders.filter(status='Completed')
    elif status_filter == 'cancelled':
        orders = orders.filter(status='Cancelled')
    else:
        status_filter = 'all'

    all_orders = customer.orders.all()
    counts = {
        'all': all_orders.count(),
        'active': all_orders.exclude(status__in=['Completed', 'Cancelled']).count(),
        'completed': all_orders.filter(status='Completed').count(),
        'cancelled': all_orders.filter(status='Cancelled').count(),
    }

    return render(
        request,
        'orderhtml/order_list.html',
        {
            'customer': customer,
            'orders': orders,
            'status_filter': status_filter,
            'counts': counts,
        },
    )


@customer_login_required
def order_detail(request, order_number):
    order = get_object_or_404(
        Order,
        order_number__iexact=order_number,
        customer=request.customer,
    )
    return render(
        request,
        'orderhtml/order_detail.html',
        {'order': order, 'customer': request.customer},
    )


@customer_login_required
def cancel_order(request, order_number):
    if request.method == 'POST':
        order = get_object_or_404(
            Order,
            order_number__iexact=order_number,
            customer=request.customer,
        )
        if order.can_cancel:
            order.status = 'Cancelled'
            order.save(update_fields=['status', 'updated_at'])
            messages.success(request, f'Order {order.order_number} has been cancelled.')
        else:
            messages.warning(
                request,
                f'Order {order.order_number} can no longer be cancelled because its status is {order.status}.',
            )
    return redirect('orderapp:order_detail', order_number=order_number)


def track_order(request):
    customer = get_logged_in_customer(request)
    tracked_order = None
    error_message = None

    initial = {}
    if request.GET.get('order_number'):
        initial['order_number'] = request.GET.get('order_number')

    if request.method == 'POST' or request.GET.get('order_number'):
        data = request.POST if request.method == 'POST' else request.GET
        form = TrackOrderForm(data)
        if form.is_valid():
            order_number = form.cleaned_data['order_number']
            email = form.cleaned_data['email']

            if customer is not None:
                tracked_order = Order.objects.filter(
                    order_number__iexact=order_number,
                    customer=customer,
                ).first()
                if tracked_order is None:
                    error_message = f'No order matching {order_number} was found under your account.'
            else:
                if not email:
                    form.add_error('email', 'Please enter the email address associated with this order, or log in first.')
                else:
                    tracked_order = Order.objects.select_related('customer').filter(
                        order_number__iexact=order_number,
                        customer__email__iexact=email,
                    ).first()
                    if tracked_order is None:
                        error_message = 'We could not find an order matching that order number and email address.'
    else:
        form = TrackOrderForm(initial=initial)

    recent_orders = customer.orders.all()[:4] if customer is not None else []

    return render(
        request,
        'orderhtml/track_order.html',
        {
            'form': form,
            'tracked_order': tracked_order,
            'error_message': error_message,
            'recent_orders': recent_orders,
            'is_logged_in': customer is not None,
        },
    )
