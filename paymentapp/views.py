from django.db.models import Sum
from django.shortcuts import get_object_or_404, render

from customerapp.utils import customer_login_required
from .models import Payment


@customer_login_required
def payment_list(request):
    customer = request.customer
    payments = customer.payments.select_related('order').all()
    paid_total = (
        payments.filter(status='Paid').aggregate(total=Sum('amount'))['total'] or 0
    )
    pending_total = (
        payments.filter(status='Pending').aggregate(total=Sum('amount'))['total'] or 0
    )

    return render(
        request,
        'paymenthtml/payment_list.html',
        {
            'customer': customer,
            'payments': payments,
            'paid_total': paid_total,
            'pending_total': pending_total,
        },
    )


@customer_login_required
def payment_detail(request, transaction_id):
    payment = get_object_or_404(
        Payment.objects.select_related('order', 'customer'),
        transaction_id__iexact=transaction_id,
        customer=request.customer,
    )
    return render(
        request,
        'paymenthtml/payment_detail.html',
        {
            'customer': request.customer,
            'payment': payment,
        },
    )
