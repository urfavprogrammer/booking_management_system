from django.db import models
from django.contrib.auth import get_user_model
from django.forms import ValidationError
from services.models import Service
from accounts.models import Customer

User = get_user_model()

class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]
    
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='bookings')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name='bookings')
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def clean(self):
        # Overlap detection
        overlapping_bookings = Booking.objects.filter(
            service=self.service,
            start_time__lt=self.end_time,
            end_time__gt=self.start_time,
        ).exclude(id=self.id)
        if overlapping_bookings.exists():
            raise ValidationError('This time slot overlaps with existing bookings.')

    @property
    def duration(self):
        return self.end_time - self.start_time

    def __str__(self):
        return f"{self.customer.user.username} - {self.service.name} ({self.start_time})"
