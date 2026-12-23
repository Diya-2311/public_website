from django.db import models


ENQUIRY_STATUS_CHOICES = [
    ('New', 'New'),
    ('In Review', 'In Review'),
    ('Resolved', 'Resolved'),
]


class ContactEnquiry(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField()
    contact_number = models.CharField(max_length=20)
    subject = models.CharField(max_length=160)
    message = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=ENQUIRY_STATUS_CHOICES,
        default='New',
    )
    admin_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Contact enquiries'

    @property
    def status_slug(self):
        return self.status.lower().replace(' ', '-')

    def __str__(self):
        return f'{self.subject} — {self.name} ({self.status})'
