from django import forms
from .models import Customer


class CustomerRegisterForm(forms.ModelForm):
    password = forms.CharField(
        label='Password',
        min_length=8,
        widget=forms.PasswordInput(
            attrs={
                'autocomplete': 'new-password',
                'placeholder': 'At least 8 characters',
                'id': 'id_password',
            }
        ),
        help_text='Use at least 8 characters.',
    )

    class Meta:
        model = Customer
        fields = ['name', 'email', 'contact_number', 'password']
        labels = {
            'name': 'Full name',
            'email': 'Email address',
            'contact_number': 'Contact number',
        }
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'autocomplete': 'name',
                    'placeholder': 'Jordan Patel',
                    'enterkeyhint': 'next',
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'autocomplete': 'username',
                    'spellcheck': 'false',
                    'placeholder': 'you@example.com',
                    'enterkeyhint': 'next',
                }
            ),
            'contact_number': forms.TextInput(
                attrs={
                    'type': 'tel',
                    'autocomplete': 'tel',
                    'inputmode': 'tel',
                    'placeholder': '+1 555 019 2834',
                    'enterkeyhint': 'next',
                }
            ),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if Customer.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists. Please log in instead.')
        return email

    def clean_name(self):
        return self.cleaned_data['name'].strip()

    def clean_contact_number(self):
        return self.cleaned_data['contact_number'].strip()

    def save(self, commit=True):
        customer = super().save(commit=False)
        customer.set_password(self.cleaned_data['password'])
        if commit:
            customer.save()
        return customer


class CustomerLoginForm(forms.Form):
    email = forms.EmailField(
        label='Email address',
        widget=forms.EmailInput(
            attrs={
                'autocomplete': 'username',
                'spellcheck': 'false',
                'placeholder': 'you@example.com',
                'enterkeyhint': 'next',
            }
        ),
    )
    password = forms.CharField(
        label='Password',
        widget=forms.PasswordInput(
            attrs={
                'autocomplete': 'current-password',
                'placeholder': 'Enter your password',
                'id': 'id_login_password',
                'enterkeyhint': 'done',
            }
        ),
    )

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()


class CustomerProfileForm(forms.ModelForm):
    class Meta:
        model = Customer
        fields = ['name', 'email', 'contact_number', 'address']
        labels = {
            'name': 'Full name',
            'email': 'Email address',
            'contact_number': 'Contact number',
            'address': 'Default service address',
        }
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'autocomplete': 'name',
                    'placeholder': 'Jordan Patel',
                }
            ),
            'email': forms.EmailInput(
                attrs={
                    'autocomplete': 'email',
                    'spellcheck': 'false',
                    'placeholder': 'you@example.com',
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
            'address': forms.Textarea(
                attrs={
                    'rows': 3,
                    'autocomplete': 'street-address',
                    'placeholder': 'House/Apt, Street, City, ZIP',
                }
            ),
        }

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        qs = Customer.objects.filter(email__iexact=email)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise forms.ValidationError('Another account is already using this email address.')
        return email

    def clean_name(self):
        return self.cleaned_data['name'].strip()

    def clean_contact_number(self):
        return self.cleaned_data['contact_number'].strip()
