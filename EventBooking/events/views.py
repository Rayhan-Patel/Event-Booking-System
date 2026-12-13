
from django.utils import timezone
from django.db.models import ProtectedError

from rest_framework.views import APIView
from rest_framework import status

from .filters import EventFilter
from common.response import api_response

from .models import Event
from .serializer import AddSeatsSerializer, EventSerializer
from .permissions import IsAdminOrReadOnly
from . import service
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser


class EventView(APIView):

    permission_classes = [IsAdminOrReadOnly]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    action = None
    throttle_scope = 'event_get'

    # GET: List, retrieve, or search events
    def get(self, request, event_id=None):

        if self.action == "search":
            return self.search(request)

        if event_id is not None:

            event = Event.objects.filter(
                id=event_id,
                event_date__gt=timezone.now()
            ).first()

            if not event:
                return api_response(
                    message="Event not found.",
                    data=None,
                    status_code=status.HTTP_404_NOT_FOUND
                )

            return api_response(
                message="Event retrieved successfully.",
                data=EventSerializer(event).data
            )

        events = Event.objects.filter(
            event_date__gt=timezone.now()
        )

        return api_response(
            message="Events retrieved successfully.",
            data=EventSerializer(events, many=True).data
        )

    # POST: Create an event or add seats
    def post(self, request, event_id=None):

        if self.action == "add_seats":
            return self.add_seats(request, event_id)

        serializer = EventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        event = service.create_event(serializer.validated_data)

        return api_response(
            message="Event created successfully.",
            data=EventSerializer(event).data,
            status_code=status.HTTP_201_CREATED
        )
    
    # PATCH: Partially update an event
    def patch(self, request, event_id):

        event = Event.objects.filter(
            id=event_id,
            event_date__gt=timezone.now()
        ).first()

        if not event:
            return api_response(
                message="Event not found.",
                data=None,
                status_code=status.HTTP_404_NOT_FOUND
            )

        serializer = EventSerializer(
            event,
            data=request.data,
            partial=True
        )

        serializer.is_valid(raise_exception=True)

        updated_event = service.update_event(
            event_id,
            serializer.validated_data
        )

        return api_response(
            message="Event updated successfully.",
            data=EventSerializer(updated_event).data
        )


    # DELETE: Delete an event
    def delete(self, request, event_id):

        event = Event.objects.filter(
            id=event_id,
            event_date__gt=timezone.now()
        ).first()

        if not event:
            return api_response(
                message="Event not found.",
                data=None,
                status_code=status.HTTP_404_NOT_FOUND
            )

        try:
            service.delete_event(event_id)
        except ProtectedError:
            return api_response(
                message="Cannot delete event because bookings exist.",
                data=None,
                status_code=status.HTTP_409_CONFLICT
            )

        return api_response(
            message="Event deleted successfully.",
            data=None
        )

    # GET: Search events using django-filter
    def search(self, request):

        events = Event.objects.filter(
            event_date__gt=timezone.now()
        )

        event_filter = EventFilter(
            request.query_params,
            queryset=events
        )

        if not event_filter.is_valid():
            return api_response(
                message="Invalid search filters.",
                data=event_filter.errors,
                status_code=status.HTTP_400_BAD_REQUEST
            )

        return api_response(
            message="Events retrieved successfully.",
            data=EventSerializer(event_filter.qs, many=True).data
        )

    # POST: Add seats
    def add_seats(self, request, event_id):

        serializer = AddSeatsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            event = service.add_event_seats(
                event_id,
                serializer.validated_data["seats"]
            )
        except Event.DoesNotExist:
            return api_response(
                message="Event not found.",
                data=None,
                status_code=status.HTTP_404_NOT_FOUND
            )

        return api_response(
            message="Seats added successfully.",
            data=EventSerializer(event).data
        )
