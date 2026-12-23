from django.contrib import admin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'transaction_id',
        'order',
        'customer',
        'amount',
        'method',
        'status',
        'paid_at',
        'created_at',
    )
    list_filter = ('status', 'method', 'created_at')
    search_fields = (
        'transaction_id',
        'gateway_reference',
        'order__order_number',
        'customer__name',
        'customer__email',
    )
    list_editable = ('status',)
    readonly_fields = ('transaction_id', 'created_at', 'updated_at')
    ordering = ('-created_at',)
