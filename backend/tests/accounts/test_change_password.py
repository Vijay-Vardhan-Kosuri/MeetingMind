import pytest


@pytest.mark.django_db
def test_change_password_validates_current_password(auth_client):
    client, user = auth_client
    bad = client.post(
        "/api/v1/auth/change-password/",
        {
            "current_password": "WrongPassword123!",
            "new_password": "NewPassword456!",
            "new_password_confirm": "NewPassword456!",
        },
        format="json",
    )
    assert bad.status_code == 400
    good = client.post(
        "/api/v1/auth/change-password/",
        {
            "current_password": "StrongPassword123!",
            "new_password": "NewPassword456!",
            "new_password_confirm": "NewPassword456!",
        },
        format="json",
    )
    assert good.status_code == 200
    user.refresh_from_db()
    assert user.check_password("NewPassword456!")
