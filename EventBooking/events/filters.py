import django_filters
from .models import Event

class EventFilter(django_filters.FilterSet):

    name = django_filters.CharFilter(
        field_name="name",
        lookup_expr="icontains"
    )

    venue = django_filters.CharFilter(
        field_name="venue",
        lookup_expr="icontains"
    )

    start_date = django_filters.DateFilter(
        field_name="event_date",
        lookup_expr="date__gte"
    )

    end_date = django_filters.DateFilter(
        field_name="event_date",
        lookup_expr="date__lte"
    )

    min_price = django_filters.NumberFilter(
        field_name="ticket_price",
        lookup_expr="gte"
    )

    max_price = django_filters.NumberFilter(
        field_name="ticket_price",
        lookup_expr="lte"
    )


    class Meta:
        model = Event
        fields = ["category"]