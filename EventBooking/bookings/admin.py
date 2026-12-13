from django.contrib import admin

# Register your models here.

from django.contrib import admin

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):

    list_display = [
        "id",
        "user",
        "event",
        "tickets",
        "total_price",
        "status",
        "booking_date",
    ]

    list_filter = [
        "status",
        "booking_date",
    ]

    search_fields = [
        "user__email",
        "event__name",
        "event__event_code",
    ]

    readonly_fields = [
        "user",
        "event",
        "tickets",
        "total_price",
        "booking_date",
        "status",
    ]
