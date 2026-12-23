from django import forms
from .models import ContactEnquiry


class ContactEnquiryForm(forms.ModelForm):
    class Meta:
        model = ContactEnquiry
        fields = ['name', 'email', 'contact_number', 'subject', 'message']
        labels = {
            'name': 'Full name',
            'email': 'Email address',
            'contact_number': 'Contact number',
            'subject': 'Subject',
            'message': 'Message',
        }
        widgets = {
            'name': forms.TextInput(
                attrs={
                    'autocomplete': 'name',
                    'placeholder': 'Diya Patel',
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
                    'placeholder': '+91 98765 43210',
                }
            ),
            'subject': forms.TextInput(
                attrs={
                    'placeholder': 'How can we help you?',
                }
            ),
            'message': forms.Textarea(
                attrs={
                    'rows': 4,
                    'placeholder': 'Share details about your enquiry or preferred time to reach you…',
                }
            ),
        }

    def clean_name(self):
        return self.cleaned_data['name'].strip()

    def clean_email(self):
        return self.cleaned_data['email'].strip().lower()

    def clean_contact_number(self):
        return self.cleaned_data['contact_number'].strip()

    def clean_subject(self):
        return self.cleaned_data['subject'].strip()

    def clean_message(self):
        return self.cleaned_data['message'].strip()
