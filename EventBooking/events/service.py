
from django.db import transaction
from django.utils import timezone

from .models import Event


@transaction.atomic
def create_event(validated_data):
    """
    Create an event and initialize available seats.
    """

    if validated_data["event_date"] <= timezone.now():
        raise ValueError("Event date and time must be in the future.")

    validated_data["available_seats"] = validated_data["total_seats"]

    event = Event.objects.create(**validated_data)

    return event


@transaction.atomic
def update_event(event_id, validated_data):
    """
    Update event details without modifying seat counts.
    """

    event = Event.objects.select_for_update().get(pk=event_id)

    updated_date_time = validated_data.get(
        "event_date",
        event.event_date
    )

    if updated_date_time <= timezone.now():
        raise ValueError("Event date and time must be in the future.")

    allowed_fields = [
        "name",
        "venue",
        "category",
        "event_date",
        "event_image",
        "ticket_price",
    ]

    for field in allowed_fields:
        if field in validated_data:
            setattr(event, field, validated_data[field])

    event.save()

    return event


@transaction.atomic
def delete_event(event_id):
    """
    Delete an event.
    """

    event = Event.objects.select_for_update().get(pk=event_id)

    event.delete()


@transaction.atomic
def add_event_seats(event_id, seats):
    """
    Increase total and available seats.
    """

    if isinstance(seats, bool) or not isinstance(seats, int) or seats < 1:
        raise ValueError("Seats must be a whole number of at least 1.")

    event = Event.objects.select_for_update().get(pk=event_id)

    event.total_seats += seats
    event.available_seats += seats

    event.save(
        update_fields=["total_seats", "available_seats", "updated_at"]
    )

    return event
