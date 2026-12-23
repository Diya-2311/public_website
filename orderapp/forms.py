from django import forms
from django.utils import timezone

from .models import Order, SERVICE_CHOICES, TIME_SLOT_CHOICES


class PlaceOrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            'service_name',
            'description',
            'service_address',
            'contact_number',
            'preferred_date',
            'preferred_slot',
        ]
        labels = {
            'service_name': 'Service',
            'description': 'Task details',
            'service_address': 'Service address',
            'contact_number': 'Contact number',
            'preferred_date': 'Preferred date',
            'preferred_slot': 'Preferred time slot',
        }
        widgets = {
            'service_name': forms.Select(choices=SERVICE_CHOICES),
            'description': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Describe the issue, room/device details, or anything our specialist should bring…',
                }
            ),
            'service_address': forms.Textarea(
                attrs={
                    'rows': 2,
                    'autocomplete': 'street-address',
                    'placeholder': 'House/Apt, Street, City, ZIP',
                }
            ),
            'contact_number': forms.TextInput(
                attrs={
                    'type': 'tel',
                    'autocomplete': 'tel',
                    'inputmode': 'tel',
                    'placeholder': '+1 555 019 2834',
                }
            ),
            'preferred_date': forms.DateInput(
                attrs={
                    'type': 'date',
                }
            ),
            'preferred_slot': forms.Select(choices=TIME_SLOT_CHOICES),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['preferred_date'].widget.attrs['min'] = timezone.localdate().isoformat()
        self.fields['service_name'].empty_label = 'Select a service…'

    def clean_preferred_date(self):
        selected_date = self.cleaned_data['preferred_date']
        if selected_date < timezone.localdate():
            raise forms.ValidationError('Please choose today or a future date.')
        return selected_date


class TrackOrderForm(forms.Form):
    order_number = forms.CharField(
        label='Order number',
        max_length=20,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'e.g. SH-2026-A1B2C3',
                'autocomplete': 'off',
                'spellcheck': 'false',
                'enterkeyhint': 'search',
            }
        ),
    )
    email = forms.EmailField(
        label='Account email (required if signed out)',
        required=False,
        widget=forms.EmailInput(
            attrs={
                'placeholder': 'you@example.com',
                'autocomplete': 'email',
                'spellcheck': 'false',
                'enterkeyhint': 'done',
            }
        ),
    )

    def clean_order_number(self):
        return self.cleaned_data['order_number'].strip().upper()

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()
