import secrets
from decimal import Decimal

from django.db import models
from django.utils import timezone


SERVICE_PRICES = {
    'Home Maintenance': Decimal('79.00'),
    'Tech & Device Support': Decimal('65.00'),
    'Cleaning & Deep Care': Decimal('95.00'),
    'Delivery & Errands': Decimal('35.00'),
    'Consultation & Setup': Decimal('85.00'),
    'Priority Assistance': Decimal('119.00'),
}

SERVICE_CHOICES = [(name, name) for name in SERVICE_PRICES]

TIME_SLOT_CHOICES = [
    ('Morning (8:00 AM - 12:00 PM)', 'Morning (8:00 AM - 12:00 PM)'),
    ('Afternoon (12:00 PM - 4:00 PM)', 'Afternoon (12:00 PM - 4:00 PM)'),
    ('Evening (4:00 PM - 8:00 PM)', 'Evening (4:00 PM - 8:00 PM)'),
]

STATUS_CHOICES = [
    ('Pending', 'Pending'),
    ('Confirmed', 'Confirmed'),
    ('In Progress', 'In Progress'),
    ('Completed', 'Completed'),
    ('Cancelled', 'Cancelled'),
]

STATUS_STEP_ORDER = ['Pending', 'Confirmed', 'In Progress', 'Completed']


def generate_order_number():
    year = timezone.now().year
    token = secrets.token_hex(3).upper()
    return f'SH-{year}-{token}'


class Order(models.Model):
    customer = models.ForeignKey(
        'customerapp.Customer',
        on_delete=models.CASCADE,
        related_name='orders',
    )
    order_number = models.CharField(max_length=20, unique=True, editable=False)
    service_name = models.CharField(max_length=80, choices=SERVICE_CHOICES)
    description = models.TextField(help_text='Briefly describe what needs to be done.')
    service_address = models.TextField()
    contact_number = models.CharField(max_length=20)
    preferred_date = models.DateField()
    preferred_slot = models.CharField(max_length=40, choices=TIME_SLOT_CHOICES)
    estimated_price = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal('0.00'))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.order_number:
            candidate = generate_order_number()
            while Order.objects.filter(order_number=candidate).exists():
                candidate = generate_order_number()
            self.order_number = candidate

        if not self.estimated_price or self.estimated_price == Decimal('0.00'):
            self.estimated_price = SERVICE_PRICES.get(self.service_name, Decimal('65.00'))

        super().save(*args, **kwargs)

    @property
    def can_cancel(self):
        return self.status in ('Pending', 'Confirmed')

    @property
    def status_index(self):
        if self.status in STATUS_STEP_ORDER:
            return STATUS_STEP_ORDER.index(self.status)
        return -1

    @property
    def status_slug(self):
        return self.status.lower().replace(' ', '-')

    @property
    def progress_steps(self):
        current = self.status_index
        steps = []
        for idx, label in enumerate(STATUS_STEP_ORDER):
            if self.status == 'Cancelled':
                state = 'cancelled'
            elif idx < current:
                state = 'done'
            elif idx == current:
                state = 'active'
            else:
                state = 'upcoming'
            steps.append({'label': label, 'state': state, 'number': idx + 1})
        return steps

    def __str__(self):
        return f'{self.order_number} - {self.service_name} ({self.status})'
