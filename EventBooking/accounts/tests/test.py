
import pytest

from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APIClient


User = get_user_model()

pytestmark = pytest.mark.django_db


# -------------------------
# FIXTURES
# -------------------------

@pytest.fixture(autouse=True)
def disable_throttling(settings):
    """
    Disable throttling during tests to prevent 429 responses.
    Preserve all other DRF settings, including JWT authentication.
    """
    settings.REST_FRAMEWORK = {
        **settings.REST_FRAMEWORK,
        "DEFAULT_THROTTLE_CLASSES": [],
    }


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def user():
    return User.objects.create_user(
        email="testuser@gmail.com",
        full_name="Test User",
        password="StrongPass@123"
    )


@pytest.fixture
def auth_urls():
    return {
        "register": reverse("register"),
        "login": reverse("login"),
        "logout": reverse("logout"),
        "refresh": reverse("token_refresh"),
    }


@pytest.fixture
def login_tokens(api_client, user, auth_urls):
    """
    Obtain real JWT tokens by calling the actual login endpoint.
    """
    response = api_client.post(
        auth_urls["login"],
        {
            "email": "testuser@gmail.com",
            "password": "StrongPass@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_200_OK

    return response.data["data"]


@pytest.fixture
def authenticated_client(api_client, login_tokens):
    """
    Authenticate using the real JWT access token.
    """
    access_token = login_tokens["access"]

    api_client.credentials(
        HTTP_AUTHORIZATION=f"Bearer {access_token}"
    )

    return api_client


# -------------------------
# REGISTER ENDPOINT TESTS
# -------------------------

def test_register_success(api_client, auth_urls):
    response = api_client.post(
        auth_urls["register"],
        {
            "email": "newuser@gmail.com",
            "full_name": "New User",
            "password": "StrongPass@123",
            "confirm_password": "StrongPass@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_201_CREATED

    # Verify the user was actually saved in the database.
    assert User.objects.filter(
        email="newuser@gmail.com"
    ).exists()


def test_register_duplicate_email(api_client, user, auth_urls):
    response = api_client.post(
        auth_urls["register"],
        {
            "email": "testuser@gmail.com",
            "full_name": "Another User",
            "password": "StrongPass@123",
            "confirm_password": "StrongPass@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    # Verify no duplicate user was created.
    assert User.objects.filter(
        email="testuser@gmail.com"
    ).count() == 1


def test_register_invalid_email(api_client, auth_urls):
    response = api_client.post(
        auth_urls["register"],
        {
            "email": "invalid-email",
            "full_name": "New User",
            "password": "StrongPass@123",
            "confirm_password": "StrongPass@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    assert User.objects.count() == 0


def test_register_missing_fields(api_client, auth_urls):
    response = api_client.post(
        auth_urls["register"],
        {
            "email": "newuser@gmail.com"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    assert User.objects.count() == 0


def test_register_password_mismatch(api_client, auth_urls):
    response = api_client.post(
        auth_urls["register"],
        {
            "email": "newuser@gmail.com",
            "full_name": "New User",
            "password": "StrongPass@123",
            "confirm_password": "DifferentPass@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    assert User.objects.count() == 0


def test_register_weak_password(api_client, auth_urls):
    response = api_client.post(
        auth_urls["register"],
        {
            "email": "newuser@gmail.com",
            "full_name": "New User",
            "password": "123",
            "confirm_password": "123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST

    assert User.objects.count() == 0


# -------------------------
# LOGIN ENDPOINT TESTS
# -------------------------

def test_login_success(api_client, user, auth_urls):
    response = api_client.post(
        auth_urls["login"],
        {
            "email": "testuser@gmail.com",
            "password": "StrongPass@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_200_OK

    assert "access" in response.data["data"]
    assert "refresh" in response.data["data"]

    assert response.data["data"]["access"]
    assert response.data["data"]["refresh"]


def test_login_wrong_password(api_client, user, auth_urls):
    response = api_client.post(
        auth_urls["login"],
        {
            "email": "testuser@gmail.com",
            "password": "WrongPassword@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_unknown_email(api_client, auth_urls):
    response = api_client.post(
        auth_urls["login"],
        {
            "email": "unknown@gmail.com",
            "password": "StrongPass@123"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_login_missing_fields(api_client, user, auth_urls):
    response = api_client.post(
        auth_urls["login"],
        {
            "email": "testuser@gmail.com"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# -------------------------
# LOGOUT ENDPOINT TESTS
# -------------------------

def test_logout_success(
    authenticated_client,
    login_tokens,
    auth_urls
):
    response = authenticated_client.post(
        auth_urls["logout"],
        {
            "refresh": login_tokens["refresh"]
        },
        format="json"
    )

    assert response.status_code == status.HTTP_200_OK

    # Try using the same refresh token after logout.
    refresh_response = authenticated_client.post(
        auth_urls["refresh"],
        {
            "refresh": login_tokens["refresh"]
        },
        format="json"
    )

    # The refresh token should now be blacklisted.
    assert refresh_response.status_code == status.HTTP_401_UNAUTHORIZED


def test_logout_without_authentication(
    api_client,
    login_tokens,
    auth_urls
):
    response = api_client.post(
        auth_urls["logout"],
        {
            "refresh": login_tokens["refresh"]
        },
        format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_logout_missing_refresh_token(
    authenticated_client,
    auth_urls
):
    response = authenticated_client.post(
        auth_urls["logout"],
        {},
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


# -------------------------
# TOKEN REFRESH TESTS
# -------------------------

def test_refresh_token_success(
    api_client,
    login_tokens,
    auth_urls
):
    response = api_client.post(
        auth_urls["refresh"],
        {
            "refresh": login_tokens["refresh"]
        },
        format="json"
    )

    assert response.status_code == status.HTTP_200_OK

    assert "access" in response.data
    assert response.data["access"]


def test_refresh_token_invalid(api_client, auth_urls):
    response = api_client.post(
        auth_urls["refresh"],
        {
            "refresh": "invalid-refresh-token"
        },
        format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


def test_refresh_token_missing(api_client, auth_urls):
    response = api_client.post(
        auth_urls["refresh"],
        {},
        format="json"
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST


def test_refresh_blacklisted_token(
    authenticated_client,
    login_tokens,
    auth_urls
):
    # Blacklist the token through the actual logout endpoint.
    logout_response = authenticated_client.post(
        auth_urls["logout"],
        {
            "refresh": login_tokens["refresh"]
        },
        format="json"
    )

    assert logout_response.status_code == status.HTTP_200_OK

    # Attempt to refresh using the blacklisted token.
    response = authenticated_client.post(
        auth_urls["refresh"],
        {
            "refresh": login_tokens["refresh"]
        },
        format="json"
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
