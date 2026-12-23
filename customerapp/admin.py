from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'contact_number', 'created_at')
    search_fields = ('name', 'email', 'contact_number')
    readonly_fields = ('password', 'created_at', 'updated_at')
    ordering = ('-created_at',)
