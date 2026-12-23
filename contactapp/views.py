from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import ContactEnquiryForm


def contact_view(request):
    if request.method == 'POST':
        form = ContactEnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save()
            messages.success(
                request,
                f'Thank you, {enquiry.name}! Your enquiry ("{enquiry.subject}") has been received. Our team will get back to you soon.',
            )
            return redirect('contactapp:contact')
    else:
        initial = {}
        subject_param = request.GET.get('subject', '').strip()
        if subject_param:
            initial['subject'] = subject_param
        form = ContactEnquiryForm(initial=initial)

    return render(
        request,
        'contacthtml/contact.html',
        {'form': form},
    )
