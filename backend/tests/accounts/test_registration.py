import pytest


@pytest.mark.django_db
def test_user_registration_success(api_client):
    resp = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "alice@example.com",
            "first_name": "Alice",
            "last_name": "Smith",
            "password": "ComplexPassword123!",
            "password_confirm": "ComplexPassword123!",
        },
        format="json",
    )
    assert resp.status_code == 201
    assert "access" in resp.data
    assert "refresh" in resp.data
    assert resp.data["user"]["email"] == "alice@example.com"


@pytest.mark.django_db
def test_user_registration_password_mismatch(api_client):
    resp = api_client.post(
        "/api/v1/auth/register/",
        {
            "email": "bob@example.com",
            "first_name": "Bob",
            "last_name": "Jones",
            "password": "ComplexPassword123!",
            "password_confirm": "DifferentPass123!",
        },
        format="json",
    )
    assert resp.status_code == 400
