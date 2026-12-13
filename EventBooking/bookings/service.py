
from django.db import transaction
from django.db.models import F
from django.utils import timezone

from rest_framework.exceptions import ValidationError, PermissionDenied

from events.models import Event
from .models import Booking


@transaction.atomic
def create_booking(user, event_id, tickets):

    if isinstance(tickets, bool) or not isinstance(tickets, int) or tickets < 1:
        raise ValidationError("Tickets must be at least 1.")

    # Lock event row on databases that support row-level locking.
    event = Event.objects.select_for_update().get(pk=event_id)

    now = timezone.now()

    if event.event_date <= now:
        raise ValidationError("Past events cannot be booked.")

    if tickets > event.available_seats:
        raise ValidationError("Not enough seats available.")

    # Conditionally decrement seats.
    # The database checks availability during the update itself.
    updated = Event.objects.filter(
        pk=event_id,
        event_date__gt=now,
        available_seats__gte=tickets
    ).update(
        available_seats=F("available_seats") - tickets,
        updated_at=now
    )

    if updated == 0:
        raise ValidationError("Not enough seats available.")

    # Save the price at the time of booking.
    total_price = event.ticket_price * tickets

    booking = Booking.objects.create(
        user=user,
        event=event,
        tickets=tickets,
        total_price=total_price,
        status=Booking.Status.CONFIRMED
    )

    return booking


@transaction.atomic
def cancel_booking(user, booking_id):

    # Lock booking row where supported.
    booking = Booking.objects.select_for_update().get(
        pk=booking_id
    )

    # Only the owner can cancel.
    if booking.user_id != user.id:
        raise PermissionDenied(
            "You cannot cancel another user's booking."
        )

    if booking.status != Booking.Status.CONFIRMED:
        raise ValidationError(
            "This booking has already been cancelled."
        )

    # Lock associated event row where supported.
    event = Event.objects.select_for_update().get(
        pk=booking.event_id
    )

    if event.event_date <= timezone.now():
        raise ValidationError(
            "Bookings cannot be cancelled after the event starts."
        )

    # Change status only if it is still confirmed.
    updated_booking = Booking.objects.filter(
        pk=booking_id,
        user_id=user.id,
        status=Booking.Status.CONFIRMED
    ).update(
        status=Booking.Status.CANCELLED
    )

    if updated_booking == 0:
        raise ValidationError(
            "This booking has already been cancelled."
        )

    # Restore seats, ensuring available seats cannot exceed total seats.
    updated_event = Event.objects.filter(
        pk=event.pk,
        available_seats__lte=F("total_seats") - booking.tickets
    ).update(
        available_seats=F("available_seats") + booking.tickets,
        updated_at=timezone.now()
    )

    if updated_event == 0:
        raise ValidationError(
            "Seats could not be restored. Please contact support."
        )

    booking.status = Booking.Status.CANCELLED

    return booking
