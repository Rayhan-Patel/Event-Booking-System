
from django.utils import timezone
from rest_framework import serializers

from .models import Event


class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event

        fields = [
            "id",
            "event_code",
            "name",
            "event_image",
            "venue",
            "category",
            "event_date",
            "ticket_price",
            "total_seats",
            "available_seats",
            "created_at",
            "updated_at",
        ]

        read_only_fields = [
            "id",
            "event_code",
            "available_seats",
            "created_at",
            "updated_at",
        ]

    def validate_event_date(self, value):
        if value <= timezone.now():
            raise serializers.ValidationError(
                "Event date and time must be in the future."
            )

        return value


class AddSeatsSerializer(serializers.Serializer):

    seats = serializers.IntegerField(
        min_value=1,
        required=True
    )
