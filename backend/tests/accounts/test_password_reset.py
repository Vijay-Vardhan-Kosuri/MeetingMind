import pytest

from apps.accounts.models import PasswordResetToken


@pytest.mark.django_db
def test_password_reset_flow(api_client, create_user):
    user = create_user(email="reset@example.com", password="OldPassword123!")
    res = api_client.post("/api/v1/auth/password-reset/", {"email": user.email}, format="json")
    assert res.status_code == 200
    token_obj = PasswordResetToken.objects.get(user=user)
    confirm = api_client.post(
        "/api/v1/auth/password-reset/confirm/",
        {
            "token": token_obj.token,
            "new_password": "NewStrongPassword456!",
            "new_password_confirm": "NewStrongPassword456!",
        },
        format="json",
    )
    assert confirm.status_code == 200
    user.refresh_from_db()
    assert user.check_password("NewStrongPassword456!")
