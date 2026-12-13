
from rest_framework import serializers

from .models import Booking


class CreateBookingSerializer(serializers.Serializer):

    tickets = serializers.IntegerField(
        min_value=1,
        required=True
    )


class BookingSerializer(serializers.ModelSerializer):

    event_code = serializers.CharField(
        source="event.event_code",
        read_only=True
    )

    event_name = serializers.CharField(
        source="event.name",
        read_only=True
    )

    event_date = serializers.DateTimeField(
        source="event.event_date",
        read_only=True
    )

    class Meta:
        model = Booking

        fields = [
            "id",
            "event",
            "event_code",
            "event_name",
            "event_date",
            "tickets",
            "total_price",
            "booking_date",
            "status",
        ]

        read_only_fields = [
            "id",
            "event",
            "event_code",
            "event_name",
            "event_date",
            "tickets",
            "total_price",
            "booking_date",
            "status",
        ]
