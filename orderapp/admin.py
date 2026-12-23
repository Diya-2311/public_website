from django.contrib import admin
from .models import Order


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        'order_number',
        'customer',
        'service_name',
        'preferred_date',
        'estimated_price',
        'status',
        'created_at',
    )
    list_filter = ('status', 'service_name', 'preferred_date')
    search_fields = ('order_number', 'customer__name', 'customer__email')
    list_editable = ('status',)
    readonly_fields = ('order_number', 'created_at', 'updated_at')
    ordering = ('-created_at',)
