
import pytest

from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import User
from events.models import Event
from bookings.models import Booking


pytestmark = pytest.mark.django_db


# ==================================================
# DISABLE THROTTLING DURING TESTS
# ==================================================

@pytest.fixture(autouse=True)
def disable_throttling(settings):
    settings.REST_FRAMEWORK = {
        **settings.REST_FRAMEWORK,
        "DEFAULT_THROTTLE_CLASSES": [],
    }


# ==================================================
# API CLIENT FIXTURE
# ==================================================

@pytest.fixture
def api_client():
    return APIClient()


# ==================================================
# USER FIXTURES
# ==================================================

@pytest.fixture
def user():
    return User.objects.create_user(
        full_name = "user",
        email="user@gmail.com",
        password="StrongPass@123",
    )


@pytest.fixture
def another_user():
    return User.objects.create_user(
        full_name = "anotheruser",
        email="another@gmail.com",
        password="StrongPass@123",
    )


# ==================================================
# JWT AUTHENTICATION FIXTURES
# ==================================================

@pytest.fixture
def authenticated_client(user):

    client = APIClient()

    response = client.post(
        reverse("login"),
        {
            "email": "user@gmail.com",
            "password": "StrongPass@123",
        },
        format="json",
    )

    assert response.status_code == 200

    access_token = response.data["data"]["access"]

    client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    return client


@pytest.fixture
def another_authenticated_client(another_user):

    client = APIClient()

    response = client.post(
        reverse("login"),
        {
            "email": "another@gmail.com",
            "password": "StrongPass@123",
        },
        format="json",
    )

    assert response.status_code == 200

    access_token = response.data["data"]["access"]

    client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    return client


# ==================================================
# EVENT FIXTURE
# ==================================================

@pytest.fixture
def event():

    return Event.objects.create(
        name="Rock Concert",
        venue="Vadodara Stadium",
        category=Event.Category.CONCERT,
        event_date=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("500.00"),
        total_seats=100,
        available_seats=100,
    )


# ==================================================
# BOOKING FIXTURE
# ==================================================

@pytest.fixture
def booking(authenticated_client, user, event):

    response = authenticated_client.post(
        reverse(
            "create-booking",
            kwargs={"event_id": event.id},
        ),
        {"tickets": 2},
        format="json",
    )

    assert response.status_code == 201
    assert response.data["message"] == "Booking confirmed successfully."

    return Booking.objects.get(
        user=user,
        event=event,
    )
# ==================================================
# URL FIXTURES
# ==================================================

@pytest.fixture
def create_booking_url(event):
    return reverse(
        "create-booking",
        kwargs={"event_id": event.id},
    )


@pytest.fixture
def my_bookings_url():
    return reverse("my-bookings")


@pytest.fixture
def cancel_booking_url(booking):
    return reverse(
        "cancel-booking",
        kwargs={"booking_id": booking.id},
    )


# ==================================================
# CREATE BOOKING TESTS
# ==================================================

def test_create_booking_success(
    authenticated_client,
    event,
    create_booking_url,
    user,
):

    payload = {
        "tickets": 2,
    }

    response = authenticated_client.post(
        create_booking_url,
        payload,
        format="json",
    )

    # Check API response
    assert response.status_code == 201
    assert response.data["message"] == "Booking confirmed successfully."

    # Check booking in database
    created_booking = Booking.objects.get(
        user=user,
        event=event,
    )

    assert created_booking.tickets == 2
    assert created_booking.total_price == Decimal("1000.00")
    assert created_booking.status == Booking.Status.CONFIRMED

    # Check event seats in database
    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 98
    assert db_event.total_seats == 100

    # Check total booking records
    assert Booking.objects.count() == 1


def test_create_booking_unauthenticated(
    api_client,
    event,
    create_booking_url,
):

    response = api_client.post(
        create_booking_url,
        {"tickets": 2},
        format="json",
    )

    # Check API response
    assert response.status_code == 401

    # Check database
    assert Booking.objects.count() == 0

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100


def test_create_booking_missing_tickets(
    authenticated_client,
    event,
    create_booking_url,
):

    response = authenticated_client.post(
        create_booking_url,
        {},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Booking.objects.count() == 0

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100


def test_create_booking_with_zero_tickets(
    authenticated_client,
    event,
    create_booking_url,
):

    response = authenticated_client.post(
        create_booking_url,
        {"tickets": 0},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Booking.objects.count() == 0

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100


def test_create_booking_with_negative_tickets(
    authenticated_client,
    event,
    create_booking_url,
):

    response = authenticated_client.post(
        create_booking_url,
        {"tickets": -2},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Booking.objects.count() == 0

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100


def test_create_booking_with_invalid_ticket_type(
    authenticated_client,
    event,
    create_booking_url,
):

    response = authenticated_client.post(
        create_booking_url,
        {"tickets": "invalid"},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Booking.objects.count() == 0

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100


def test_create_booking_with_insufficient_seats(
    authenticated_client,
    event,
    create_booking_url,
):

    # Prepare initial database state
    event.available_seats = 1
    event.save(update_fields=["available_seats"])

    response = authenticated_client.post(
        create_booking_url,
        {"tickets": 2},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Booking.objects.count() == 0

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 1
    assert db_event.total_seats == 100


def test_create_booking_for_past_event(
    authenticated_client,
    event,
    create_booking_url,
):

    # Prepare initial database state
    event.event_date = timezone.now() - timedelta(days=1)
    event.save(update_fields=["event_date"])

    response = authenticated_client.post(
        create_booking_url,
        {"tickets": 2},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Booking.objects.count() == 0

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100
    assert db_event.event_date < timezone.now()


def test_create_booking_for_nonexistent_event(
    authenticated_client,
):

    url = reverse(
        "create-booking",
        kwargs={"event_id": 99999},
    )

    response = authenticated_client.post(
        url,
        {"tickets": 2},
        format="json",
    )

    # Check API response
    assert response.status_code == 404

    # Check database
    assert Booking.objects.count() == 0
    assert not Event.objects.filter(id=99999).exists()


# ==================================================
# GET MY BOOKINGS TESTS
# ==================================================

def test_get_my_bookings_success(
    authenticated_client,
    booking,
    my_bookings_url,
):

    response = authenticated_client.get(
        my_bookings_url,
    )

    # Check API response
    assert response.status_code == 200
    assert response.data["message"] == "Your bookings retrieved successfully."

    assert len(response.data["data"]) == 1
    assert response.data["data"][0]["id"] == booking.id

    # Check database
    db_booking = Booking.objects.get(id=booking.id)

    assert db_booking.status == Booking.Status.CONFIRMED
    assert db_booking.tickets == 2
    assert Booking.objects.count() == 1


def test_get_my_bookings_only_returns_own_bookings(
    authenticated_client,
    another_authenticated_client,
    user,
    another_user,
    event,
    my_bookings_url):

    # Create own booking through API
    own_response = authenticated_client.post(
        reverse(
            "create-booking",
            kwargs={"event_id": event.id},
        ),
        {"tickets": 2},
        format="json",
    )

    assert own_response.status_code == 201

    own_booking = Booking.objects.get(
        user=user,
        event=event,
    )

    # Create another user's booking through API
    other_response = another_authenticated_client.post(
        reverse(
            "create-booking",
            kwargs={"event_id": event.id},
        ),
        {"tickets": 3},
        format="json",
    )

    assert other_response.status_code == 201

    other_booking = Booking.objects.get(
        user=another_user,
        event=event,
    )

    # Get current user's bookings
    response = authenticated_client.get(
        my_bookings_url,
    )

    # Check API response
    assert response.status_code == 200

    returned_bookings = response.data["data"]

    assert len(returned_bookings) == 1
    assert returned_bookings[0]["id"] == own_booking.id
    assert returned_bookings[0]["id"] != other_booking.id

    # Check database
    assert Booking.objects.count() == 2

    assert Booking.objects.filter(
        id=own_booking.id,
        user=user,
    ).exists()

    assert Booking.objects.filter(
        id=other_booking.id,
        user=another_user,
    ).exists()

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 95


def test_get_my_bookings_when_empty(
    authenticated_client,
    my_bookings_url,
):

    response = authenticated_client.get(
        my_bookings_url,
    )

    # Check API response
    assert response.status_code == 200
    assert response.data["data"] == []

    # Check database
    assert Booking.objects.count() == 0


def test_get_my_bookings_unauthenticated(
    api_client,
    booking,
    my_bookings_url,
):

    response = api_client.get(
        my_bookings_url,
    )

    # Check API response
    assert response.status_code == 401

    # Check database
    assert Booking.objects.count() == 1

    db_booking = Booking.objects.get(id=booking.id)

    assert db_booking.status == Booking.Status.CONFIRMED


# ==================================================
# CANCEL BOOKING TESTS
# ==================================================

def test_cancel_booking_success(
    authenticated_client,
    booking,
    event,
    cancel_booking_url,
):

    response = authenticated_client.patch(
        cancel_booking_url,
    )

    # Check API response
    assert response.status_code == 200
    assert response.data["message"] == "Booking cancelled successfully."

    # Check booking in database
    db_booking = Booking.objects.get(id=booking.id)

    assert db_booking.status == Booking.Status.CANCELLED
    assert db_booking.tickets == 2
    assert db_booking.total_price == Decimal("1000.00")

    # Check event seats in database
    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100
    assert db_event.total_seats == 100


def test_cancel_booking_unauthenticated(
    api_client,
    booking,
    event,
    cancel_booking_url,
):

    response = api_client.patch(
        cancel_booking_url,
    )

    # Check API response
    assert response.status_code == 401

    # Check booking database state
    db_booking = Booking.objects.get(id=booking.id)

    assert db_booking.status == Booking.Status.CONFIRMED

    # Check event database state
    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 98


def test_cancel_another_users_booking_forbidden(
    another_authenticated_client,
    booking,
    event,
    cancel_booking_url,
):

    response = another_authenticated_client.patch(
        cancel_booking_url,
    )

    # Check API response
    assert response.status_code == 403

    # Check booking database state
    db_booking = Booking.objects.get(id=booking.id)

    assert db_booking.status == Booking.Status.CONFIRMED

    # Check event database state
    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 98


def test_cancel_booking_twice(
    authenticated_client,
    booking,
    event,
    cancel_booking_url,
):

    # First cancellation
    first_response = authenticated_client.patch(
        cancel_booking_url,
    )

    assert first_response.status_code == 200

    db_booking = Booking.objects.get(id=booking.id)
    assert db_booking.status == Booking.Status.CANCELLED

    db_event = Event.objects.get(id=event.id)
    assert db_event.available_seats == 100

    # Second cancellation
    second_response = authenticated_client.patch(
        cancel_booking_url,
    )

    assert second_response.status_code == 400

    # Check database after second cancellation
    db_booking = Booking.objects.get(id=booking.id)
    assert db_booking.status == Booking.Status.CANCELLED

    db_event = Event.objects.get(id=event.id)

    # Seats must not be restored a second time
    assert db_event.available_seats == 100
    assert db_event.total_seats == 100


def test_cancel_booking_after_event_started(
    authenticated_client,
    booking,
    event,
    cancel_booking_url,
):

    # Prepare initial database state
    event.event_date = timezone.now() - timedelta(days=1)
    event.save(update_fields=["event_date"])

    response = authenticated_client.patch(
        cancel_booking_url,
    )

    # Check API response
    assert response.status_code == 400

    # Check booking database state
    db_booking = Booking.objects.get(id=booking.id)

    assert db_booking.status == Booking.Status.CONFIRMED

    # Check event database state
    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 98


def test_cancel_nonexistent_booking(
    authenticated_client,
    event,
):

    url = reverse(
        "cancel-booking",
        kwargs={"booking_id": 99999},
    )

    response = authenticated_client.patch(url)

    # Check API response
    assert response.status_code == 404

    # Check database
    assert not Booking.objects.filter(id=99999).exists()

    db_event = Event.objects.get(id=event.id)

    assert db_event.available_seats == 100
