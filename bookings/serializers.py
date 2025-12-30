from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from .models import Booking, Service
from services.serializers import ServiceSerializer
from accounts.serializers import UserSerializer

class BookingSerializer(serializers.ModelSerializer):
    service = ServiceSerializer(read_only=True)
    service_id = serializers.PrimaryKeyRelatedField(
        queryset=Service.objects.all(), source='service', write_only=True
    )
    customer = UserSerializer(read_only=True)
    
    class Meta:
        model = Booking
        fields = ['id', 'customer', 'service', 'service_id', 'start_time', 'end_time', 
                 'status', 'notes', 'created_at']
        read_only_fields = ['created_at']

    def validate(self, data):
        start_time = data['start_time']
        service = data['service']
        
        # End time must be after start time
        if data['end_time'] <= start_time:
            raise serializers.ValidationError("End time must be after start time")
        
        # Duration should match service duration
        expected_duration = timedelta(minutes=service.duration_minutes)
        if data['end_time'] - start_time != expected_duration:
            raise serializers.ValidationError(
                f"Duration must be exactly {service.duration_minutes} minutes"
            )
        
        # Can't book in the past
        if start_time < timezone.now():
            raise serializers.ValidationError("Cannot book in the past")
            
        return data

    def create(self, validated_data):
        # Trigger overlap detection
        booking = Booking(**validated_data)
        booking.full_clean()  # Runs model validation
        booking.save()
        return booking
