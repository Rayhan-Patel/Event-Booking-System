
from django.urls import path
from .views import EventView

urlpatterns = [
    path(
        "events/",
        EventView.as_view(),
        name="events"
    ),
    path(
        "events/search/",
        EventView.as_view(action="search"),
        name="event-search"
    ),
    path(
        "events/<int:event_id>",
        EventView.as_view(),
        name="event-detail"
    ),
    path(
        "events/<int:event_id>/add-seats/",
        EventView.as_view(action="add_seats"),
        name="add-event-seats"
    ),
]
