from django.contrib import admin
from .models import Service, WebsiteSetting


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'highlight_tag', 'is_active', 'display_order')
    list_filter = ('category', 'is_active')
    search_fields = ('name', 'description')
    list_editable = ('price', 'is_active', 'display_order')
    ordering = ('display_order', 'name')


@admin.register(WebsiteSetting)
class WebsiteSettingAdmin(admin.ModelAdmin):
    list_display = ('site_name', 'support_email', 'support_phone', 'support_hours', 'updated_at')
