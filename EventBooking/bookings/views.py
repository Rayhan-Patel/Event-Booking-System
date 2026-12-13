
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.exceptions import ValidationError, PermissionDenied

from common.response import api_response

from events.models import Event
from .models import Booking
from .serializer import CreateBookingSerializer, BookingSerializer
from . import service


class BookingView(APIView):

    permission_classes = [IsAuthenticated]
    action = None

    def get_throttles(self):

        if self.request.method == "GET":
            self.throttle_scope = "booking_read"

        elif self.action == "cancel":
            self.throttle_scope = "booking_cancel"

        elif self.request.method == "POST":
            self.throttle_scope = "booking_create"

        else:
            self.throttle_scope = None

        return super().get_throttles()

    # Get logged-in user's bookings
    def get(self, request):

        bookings = Booking.objects.filter(
            user=request.user
        ).select_related("event")

        return api_response(
            message="Your bookings retrieved successfully.",
            data=BookingSerializer(bookings, many=True).data
        )

    # Create booking
    def post(self, request, event_id=None):

        serializer = CreateBookingSerializer(data=request.data)

        if not serializer.is_valid():
            return api_response(
                message="Invalid booking details.",
                data=serializer.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        try:
            booking = service.create_booking(
                user=request.user,
                event_id=event_id,
                tickets=serializer.validated_data["tickets"]
            )

        except Event.DoesNotExist:
            return api_response(
                message="Event not found.",
                data=None,
                status_code=status.HTTP_404_NOT_FOUND
            )

        except ValidationError as exc:
            return api_response(
                message="Booking could not be completed.",
                data=exc.detail,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        return api_response(
            message="Booking confirmed successfully.",
            data=BookingSerializer(booking).data,
            status_code=status.HTTP_201_CREATED
        )

    # Cancel booking using PATCH
    def patch(self, request, booking_id=None):

        if self.action == "cancel":
            return self.cancel(request, booking_id)

        return api_response(
            message="Invalid operation.",
            data=None,
            status_code=status.HTTP_400_BAD_REQUEST
        )

    # Cancel booking service handler
    def cancel(self, request, booking_id):

        try:
            booking = service.cancel_booking(
                user=request.user,
                booking_id=booking_id
            )

        except Booking.DoesNotExist:
            return api_response(
                message="Booking not found.",
                data=None,
                status_code=status.HTTP_404_NOT_FOUND
            )

        except Event.DoesNotExist:
            return api_response(
                message="Associated event not found.",
                data=None,
                status_code=status.HTTP_404_NOT_FOUND
            )

        except PermissionDenied as exc:
            return api_response(
                message="Permission denied.",
                data=exc.detail,
                status_code=status.HTTP_403_FORBIDDEN
            )

        except ValidationError as exc:
            return api_response(
                message="Booking cancellation could not be completed.",
                data=exc.detail,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        return api_response(
            message="Booking cancelled successfully.",
            data=BookingSerializer(booking).data
        )
