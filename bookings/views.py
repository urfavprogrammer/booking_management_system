import logging
from django.core.mail import send_mail
from django.conf import settings
from rest_framework import viewsets, filters
from rest_framework.permissions import IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from .models import Booking
from .serializers import BookingSerializer
from accounts.models import Customer

logger = logging.getLogger(__name__)

class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.select_related('customer__user', 'service')
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['service', 'status', 'start_time', 'end_time']
    search_fields = ['notes']
    ordering_fields = ['start_time', 'created_at']
    ordering = ['-start_time']

    def get_queryset(self):
        return self.queryset.filter(customer__user=self.request.user)

    def perform_create(self, serializer):
        booking = serializer.save(customer=Customer.objects.get(user=self.request.user))
        self.send_booking_email(booking)
        return booking

    def send_booking_email(self, booking):
        subject = f'New Booking: {booking.service.name}'
        message = f'''
        Your booking has been created:
        Service: {booking.service.name}
        Date/Time: {booking.start_time}
        Duration: {booking.service.duration_minutes} minutes
        Status: {booking.get_status_display()}
        '''
        
        send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [booking.customer.user.email],
            fail_silently=False,
        )
