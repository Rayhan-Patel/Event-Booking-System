
from django.urls import path

from .views import BookingView


urlpatterns = [

    # Book tickets
    path(
        "events/<int:event_id>/book",
        BookingView.as_view(),
        name="create-booking"
    ),

    # Get logged-in user's bookings
    path(
        "bookings/me/",
        BookingView.as_view(),
        name="my-bookings"
    ),

    # Cancel booking
    path(
        "bookings/<int:booking_id>/cancel/",
        BookingView.as_view(action="cancel"),
        name="cancel-booking"
    ),

]
