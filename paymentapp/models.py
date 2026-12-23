import secrets

from django.db import models
from django.utils import timezone


PAYMENT_METHOD_CHOICES = [
    ('Pending Selection', 'Pending Selection'),
    ('Cash on Service', 'Cash on Service'),
    ('UPI', 'UPI'),
    ('Card', 'Card'),
    ('Net Banking', 'Net Banking'),
    ('Wallet', 'Wallet'),
]

PAYMENT_STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Paid', 'Paid'),
    ('Failed', 'Failed'),
    ('Refunded', 'Refunded'),
]


def generate_transaction_id():
    year = timezone.now().year
    token = secrets.token_hex(4).upper()
    return f'TXN-{year}-{token}'


class Payment(models.Model):
    order = models.ForeignKey(
        'orderapp.Order',
        on_delete=models.CASCADE,
        related_name='payments',
    )
    customer = models.ForeignKey(
        'customerapp.Customer',
        on_delete=models.CASCADE,
        related_name='payments',
    )
    transaction_id = models.CharField(max_length=28, unique=True, editable=False)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(
        max_length=30,
        choices=PAYMENT_METHOD_CHOICES,
        default='Pending Selection',
    )
    status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default='Pending',
    )
    gateway_reference = models.CharField(
        max_length=100,
        blank=True,
        help_text='Optional reference ID once a payment gateway is integrated.',
    )
    notes = models.TextField(blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            candidate = generate_transaction_id()
            while Payment.objects.filter(transaction_id=candidate).exists():
                candidate = generate_transaction_id()
            self.transaction_id = candidate

        if self.status == 'Paid' and self.paid_at is None:
            self.paid_at = timezone.now()

        super().save(*args, **kwargs)

    @property
    def status_slug(self):
        return self.status.lower().replace(' ', '-')

    def __str__(self):
        return f'{self.transaction_id} - ₹{self.amount} ({self.status})'
