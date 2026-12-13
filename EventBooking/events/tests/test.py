from django.test import TestCase

# Create your tests here.

import pytest

from datetime import timedelta
from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from events.models import Event
from accounts.models import User


pytestmark = pytest.mark.django_db


# --------------------------------------------------
# Disable throttling during tests
# --------------------------------------------------

@pytest.fixture(autouse=True)
def disable_throttling(settings):
    settings.REST_FRAMEWORK = {
        **settings.REST_FRAMEWORK,
        "DEFAULT_THROTTLE_CLASSES": [],
    }


# --------------------------------------------------
# API client fixtures
# --------------------------------------------------

@pytest.fixture
def api_client():
    return APIClient()


# --------------------------------------------------
# User fixtures
# --------------------------------------------------

@pytest.fixture
def admin_user():
    return User.objects.create_user(
        full_name = "admin",
        email="admin@gmail.com",
        password="StrongPass@123",
        is_staff=True,
    )


@pytest.fixture
def normal_user():
    return User.objects.create_user(
        full_name="user",
        email="user@gmail.com",
        password="StrongPass@123",
    )


# --------------------------------------------------
# JWT authentication fixtures
# --------------------------------------------------

@pytest.fixture
def admin_client(api_client, admin_user):

    response = api_client.post(
        reverse("login"),
        {
            "email": "admin@gmail.com",
            "password": "StrongPass@123",
        },
        format="json",
    )

    assert response.status_code == 200

    access_token = response.data["data"]["access"]

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    return api_client


@pytest.fixture
def user_client(api_client, normal_user):

    response = api_client.post(
        reverse("login"),
        {
            "email": "user@gmail.com",
            "password": "StrongPass@123",
        },
        format="json",
    )

    assert response.status_code == 200

    access_token = response.data["data"]["access"]

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    return api_client


# --------------------------------------------------
# Event fixture
# --------------------------------------------------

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


# --------------------------------------------------
# URL fixtures
# --------------------------------------------------

@pytest.fixture
def event_list_url():
    return reverse("events")


@pytest.fixture
def event_search_url():
    return reverse("event-search")


@pytest.fixture
def event_detail_url(event):
    return reverse(
        "event-detail",
        kwargs={"event_id": event.id},
    )


@pytest.fixture
def add_seats_url(event):
    return reverse(
        "add-event-seats",
        kwargs={"event_id": event.id},
    )


# ==================================================
# CREATE EVENT TESTS
# ==================================================

def test_create_event_success(admin_client):

    url = reverse("events")

    payload = {
        "name": "Rock Concert",
        "venue": "Vadodara Stadium",
        "category": "concert",
        "event_date": (
            timezone.now() + timedelta(days=10)
        ).isoformat(),
        "ticket_price": "500.00",
        "total_seats": 100,
    }

    response = admin_client.post(
        url,
        payload,
        format="json",
    )

    # Check API response
    assert response.status_code == 201
    assert response.data["message"] == "Event created successfully."

    # Check database
    event = Event.objects.get(name="Rock Concert")

    assert event.venue == "Vadodara Stadium"
    assert event.category == "concert"
    assert event.ticket_price == Decimal("500.00")
    assert event.total_seats == 100
    assert event.available_seats == 100
    assert event.event_code == f"EVT{event.id:04d}"

    assert Event.objects.count() == 1


def test_create_event_by_normal_user_forbidden(user_client):

    url = reverse("events")

    payload = {
        "name": "Rock Concert",
        "venue": "Vadodara Stadium",
        "category": "concert",
        "event_date": (
            timezone.now() + timedelta(days=10)
        ).isoformat(),
        "ticket_price": "500.00",
        "total_seats": 100,
    }

    response = user_client.post(
        url,
        payload,
        format="json",
    )

    # Check API response
    assert response.status_code == 403

    # Check database
    assert Event.objects.count() == 0


def test_create_event_unauthenticated(api_client):

    url = reverse("events")

    payload = {
        "name": "Rock Concert",
        "venue": "Vadodara Stadium",
        "category": "concert",
        "event_date": (
            timezone.now() + timedelta(days=10)
        ).isoformat(),
        "ticket_price": "500.00",
        "total_seats": 100,
    }

    response = api_client.post(
        url,
        payload,
        format="json",
    )

    # Check API response
    assert response.status_code == 401

    # Check database
    assert Event.objects.count() == 0


def test_create_event_missing_required_field(admin_client):

    url = reverse("events")

    payload = {
        "name": "Rock Concert",
        "venue": "Vadodara Stadium",
        "category": "concert",
        "event_date": (
            timezone.now() + timedelta(days=10)
        ).isoformat(),
        "ticket_price": "500.00",
    }

    response = admin_client.post(
        url,
        payload,
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Event.objects.count() == 0


def test_create_event_with_past_date(admin_client):

    url = reverse("events")

    payload = {
        "name": "Past Concert",
        "venue": "Vadodara Stadium",
        "category": "concert",
        "event_date": (
            timezone.now() - timedelta(days=1)
        ).isoformat(),
        "ticket_price": "500.00",
        "total_seats": 100,
    }

    response = admin_client.post(
        url,
        payload,
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    assert Event.objects.count() == 0


# ==================================================
# GET EVENT LIST TESTS
# ==================================================

def test_get_events_success(user_client, event):

    url = reverse("events")

    response = user_client.get(url)

    # Check API response
    assert response.status_code == 200
    assert response.data["message"] == "Events retrieved successfully."
    assert len(response.data["data"]) == 1

    returned_event = response.data["data"][0]

    assert returned_event["id"] == event.id
    assert returned_event["name"] == event.name

    # Check database
    assert Event.objects.filter(id=event.id).exists()


def test_get_events_unauthenticated(api_client, event):

    url = reverse("events")

    response = api_client.get(url)

    # Check API response
    assert response.status_code == 401

    # Check database remains unchanged
    assert Event.objects.count() == 1
    assert Event.objects.get(id=event.id).name == "Rock Concert"


def test_get_events_excludes_past_events(user_client, event):

    event.event_date = timezone.now() - timedelta(days=1)
    event.save(update_fields=["event_date"])

    url = reverse("events")

    response = user_client.get(url)

    # Check API response
    assert response.status_code == 200
    assert response.data["data"] == []

    # Check database
    assert Event.objects.count() == 1
    assert Event.objects.get(id=event.id).event_date < timezone.now()


# ==================================================
# GET EVENT DETAIL TESTS
# ==================================================

def test_get_event_detail_success(user_client, event, event_detail_url):

    response = user_client.get(event_detail_url)

    # Check API response
    assert response.status_code == 200
    assert response.data["message"] == "Event retrieved successfully."
    assert response.data["data"]["id"] == event.id
    assert response.data["data"]["name"] == "Rock Concert"

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.name == "Rock Concert"
    assert db_event.available_seats == 100


def test_get_nonexistent_event(user_client):

    url = reverse(
        "event-detail",
        kwargs={"event_id": 99999},
    )

    response = user_client.get(url)

    # Check API response
    assert response.status_code == 404

    # Check database
    assert not Event.objects.filter(id=99999).exists()


def test_get_past_event(user_client, event, event_detail_url):

    event.event_date = timezone.now() - timedelta(days=1)
    event.save(update_fields=["event_date"])

    response = user_client.get(event_detail_url)

    # Check API response
    assert response.status_code == 404

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.event_date < timezone.now()
    assert db_event.name == "Rock Concert"


# ==================================================
# SEARCH EVENT TESTS
# ==================================================

def test_search_events_by_name(user_client, event, event_search_url):

    response = user_client.get(
        event_search_url,
        {"name": "Rock"},
    )

    # Check API response
    assert response.status_code == 200
    assert len(response.data["data"]) == 1
    assert response.data["data"][0]["id"] == event.id

    # Check database
    assert Event.objects.filter(
        id=event.id,
        name__icontains="Rock",
    ).exists()


def test_search_events_by_category(user_client, event, event_search_url):

    response = user_client.get(
        event_search_url,
        {"category": "concert"},
    )

    # Check API response
    assert response.status_code == 200
    assert len(response.data["data"]) == 1
    assert response.data["data"][0]["category"] == "concert"

    # Check database
    assert Event.objects.filter(
        id=event.id,
        category="concert",
    ).exists()


def test_search_events_with_no_match(user_client, event, event_search_url):

    response = user_client.get(
        event_search_url,
        {"name": "Nonexistent Event"},
    )

    # Check API response
    assert response.status_code == 200
    assert response.data["data"] == []

    # Check database
    assert Event.objects.count() == 1
    assert Event.objects.filter(id=event.id).exists()


# ==================================================
# UPDATE EVENT TESTS
# ==================================================

def test_update_event_success(admin_client, event):

    url = reverse(
        "event-detail",
        kwargs={"event_id": event.id},
    )

    payload = {
        "name": "Updated Rock Concert",
        "venue": "New Vadodara Stadium",
        "ticket_price": "750.00",
    }

    response = admin_client.patch(
        url,
        payload,
        format="json",
    )

    # Check API response
    assert response.status_code == 200
    assert response.data["message"] == "Event updated successfully."
    assert response.data["data"]["name"] == "Updated Rock Concert"

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.name == "Updated Rock Concert"
    assert db_event.venue == "New Vadodara Stadium"
    assert db_event.ticket_price == Decimal("750.00")

    # Unmodified fields must remain unchanged
    assert db_event.category == Event.Category.CONCERT
    assert db_event.total_seats == 100
    assert db_event.available_seats == 100


def test_update_event_by_normal_user_forbidden(user_client, event):

    url = reverse(
        "event-detail",
        kwargs={"event_id": event.id},
    )

    response = user_client.patch(
        url,
        {"name": "Unauthorized Update"},
        format="json",
    )

    # Check API response
    assert response.status_code == 403

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.name == "Rock Concert"


def test_update_event_with_invalid_price(admin_client, event):

    url = reverse(
        "event-detail",
        kwargs={"event_id": event.id},
    )

    response = admin_client.patch(
        url,
        {"ticket_price": "-100"},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.ticket_price == Decimal("500.00")


def test_update_nonexistent_event(admin_client):

    url = reverse(
        "event-detail",
        kwargs={"event_id": 99999},
    )

    response = admin_client.patch(
        url,
        {"name": "Updated Event"},
        format="json",
    )

    # Check API response
    assert response.status_code == 404

    # Check database
    assert not Event.objects.filter(id=99999).exists()


# ==================================================
# DELETE EVENT TESTS
# ==================================================

def test_delete_event_success(admin_client, event):

    url = reverse(
        "event-detail",
        kwargs={"event_id": event.id},
    )

    event_id = event.id

    response = admin_client.delete(url)

    # Check API response
    assert response.status_code == 200
    assert response.data["message"] == "Event deleted successfully."

    # Check database
    assert not Event.objects.filter(id=event_id).exists()
    assert Event.objects.count() == 0


def test_delete_event_by_normal_user_forbidden(user_client, event):

    url = reverse(
        "event-detail",
        kwargs={"event_id": event.id},
    )

    response = user_client.delete(url)

    # Check API response
    assert response.status_code == 403

    # Check database
    assert Event.objects.filter(id=event.id).exists()

    db_event = Event.objects.get(id=event.id)

    assert db_event.name == "Rock Concert"
    assert db_event.available_seats == 100


def test_delete_nonexistent_event(admin_client):

    url = reverse(
        "event-detail",
        kwargs={"event_id": 99999},
    )

    response = admin_client.delete(url)

    # Check API response
    assert response.status_code == 404

    # Check database
    assert not Event.objects.filter(id=99999).exists()


# ==================================================
# ADD SEATS TESTS
# ==================================================

def test_add_seats_success(admin_client, event, add_seats_url):

    response = admin_client.post(
        add_seats_url,
        {"seats": 50},
        format="json",
    )

    # Check API response
    assert response.status_code == 200
    assert response.data["message"] == "Seats added successfully."

    assert response.data["data"]["total_seats"] == 150
    assert response.data["data"]["available_seats"] == 150

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.total_seats == 150
    assert db_event.available_seats == 150


def test_add_seats_by_normal_user_forbidden(user_client, event, add_seats_url):

    response = user_client.post(
        add_seats_url,
        {"seats": 50},
        format="json",
    )

    # Check API response
    assert response.status_code == 403

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.total_seats == 100
    assert db_event.available_seats == 100


def test_add_zero_seats(admin_client, event, add_seats_url):

    response = admin_client.post(
        add_seats_url,
        {"seats": 0},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.total_seats == 100
    assert db_event.available_seats == 100


def test_add_negative_seats(admin_client, event, add_seats_url):

    response = admin_client.post(
        add_seats_url,
        {"seats": -10},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.total_seats == 100
    assert db_event.available_seats == 100


def test_add_seats_missing_field(admin_client, event, add_seats_url):

    response = admin_client.post(
        add_seats_url,
        {},
        format="json",
    )

    # Check API response
    assert response.status_code == 400

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.total_seats == 100
    assert db_event.available_seats == 100


def test_add_seats_unauthenticated(api_client, event, add_seats_url):

    response = api_client.post(
        add_seats_url,
        {"seats": 50},
        format="json",
    )

    # Check API response
    assert response.status_code == 401

    # Check database
    db_event = Event.objects.get(id=event.id)

    assert db_event.total_seats == 100
    assert db_event.available_seats == 100
