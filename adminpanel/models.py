from django.db import models


SERVICE_CATEGORY_CHOICES = [
    ('Home', 'Home'),
    ('Tech', 'Tech'),
    ('Support', 'Support'),
]


class Service(models.Model):
    name = models.CharField(max_length=100, unique=True)
    category = models.CharField(max_length=20, choices=SERVICE_CATEGORY_CHOICES, default='Home')
    description = models.TextField()
    price = models.DecimalField(max_digits=8, decimal_places=2)
    highlight_tag = models.CharField(
        max_length=40,
        blank=True,
        help_text='Short badge shown on cards, e.g. Same-day slots',
    )
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['display_order', 'name']

    def __str__(self):
        return f'{self.name} (₹{self.price})'


class WebsiteSetting(models.Model):
    site_name = models.CharField(max_length=80, default='Service Hub')
    tagline = models.CharField(
        max_length=200,
        default='Your trusted partner for dependable home, tech, and everyday services.',
    )
    support_email = models.EmailField(default='hello@servicehub.example')
    support_phone = models.CharField(max_length=30, default='+91 800 555 0199')
    support_hours = models.CharField(max_length=80, default='Mon–Sun, 7:00 AM – 9:00 PM')
    office_address = models.TextField(blank=True, default='Bengaluru, India')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Website setting'
        verbose_name_plural = 'Website settings'

    def save(self, *args, **kwargs):
        # Keep a single active configuration row
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return self.site_name
