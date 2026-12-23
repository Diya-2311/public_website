from django import forms
from .models import Service, WebsiteSetting


class StaffLoginForm(forms.Form):
    username = forms.CharField(
        label='Admin username',
        max_length=150,
        widget=forms.TextInput(
            attrs={
                'autocomplete': 'username',
                'spellcheck': 'false',
                'placeholder': 'Enter staff username',
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(
            attrs={
                'autocomplete': 'current-password',
                'placeholder': 'Enter your password',
                'id': 'id_admin_password',
            }
        ),
    )


class ServiceForm(forms.ModelForm):
    class Meta:
        model = Service
        fields = [
            'name',
            'category',
            'price',
            'highlight_tag',
            'description',
            'display_order',
            'is_active',
        ]
        labels = {
            'name': 'Service name',
            'category': 'Category',
            'price': 'Price (₹)',
            'highlight_tag': 'Availability badge',
            'description': 'Description',
            'display_order': 'Display order',
            'is_active': 'Visible on website',
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'e.g. Appliance Repair'}),
            'price': forms.NumberInput(attrs={'step': '0.01', 'min': '0', 'placeholder': '499.00'}),
            'highlight_tag': forms.TextInput(attrs={'placeholder': 'e.g. Same-day slots'}),
            'description': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Short description shown to customers…'}),
            'display_order': forms.NumberInput(attrs={'min': '0'}),
        }


class WebsiteSettingForm(forms.ModelForm):
    class Meta:
        model = WebsiteSetting
        fields = [
            'site_name',
            'tagline',
            'support_email',
            'support_phone',
            'support_hours',
            'office_address',
        ]
        labels = {
            'site_name': 'Website name',
            'tagline': 'Footer tagline',
            'support_email': 'Support email',
            'support_phone': 'Support phone',
            'support_hours': 'Support hours',
            'office_address': 'Office address',
        }
        widgets = {
            'tagline': forms.TextInput(attrs={'placeholder': 'Short brand description'}),
            'support_email': forms.EmailInput(attrs={'spellcheck': 'false'}),
            'support_phone': forms.TextInput(attrs={'type': 'tel', 'inputmode': 'tel'}),
            'office_address': forms.Textarea(attrs={'rows': 2}),
        }
