
from django.db import models, transaction
from django.db.models import Q, F
from django.core.validators import MinValueValidator


class Event(models.Model):

    # Available event categories
    class Category(models.TextChoices):
        CONCERT = "concert", "Concert"
        CONFERENCE = "conference", "Conference"
        SPORTS = "sports", "Sports"
        THEATRE = "theatre", "Theatre"

    # Automatically generated from the database ID
    event_code = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
        null=True,
        blank=True
    )

    name = models.CharField(max_length=200)

    venue = models.CharField(max_length=255)

    category = models.CharField(
        max_length=20,
        choices=Category.choices
    )

    event_date = models.DateTimeField()

    ticket_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )

    total_seats = models.PositiveIntegerField(
        validators=[MinValueValidator(1)]
    )

    available_seats = models.PositiveIntegerField(
        validators=[MinValueValidator(0)]
    )

    event_image = models.ImageField(
    upload_to="events/",
    null=True,
    blank=True
)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["event_date"]

        constraints = [
            models.CheckConstraint(
                condition=Q(available_seats__lte=F("total_seats")),
                name="available_seats_not_above_total"
            ),
            models.CheckConstraint(
                condition=Q(total_seats__gte=1),
                name="event_total_seats_at_least_one"
            ),
            models.CheckConstraint(
                condition=Q(ticket_price__gte=0),
                name="event_ticket_price_nonnegative"
            )
        ]

    def save(self, *args, **kwargs):

        # Generate event code when creating a new event
        if self._state.adding:

            with transaction.atomic():

                super().save(*args, **kwargs)

                self.event_code = f"EVT{self.pk:04d}"

                type(self).objects.filter(pk=self.pk).update(
                    event_code=self.event_code
                )

            return

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.event_code} - {self.name}"
