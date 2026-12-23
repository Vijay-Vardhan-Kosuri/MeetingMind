import pytest

from apps.accounts.models import EmailVerificationToken


@pytest.mark.django_db
def test_email_verification_flow(api_client, create_user):
    user = create_user(email="verify@example.com", is_email_verified=False)
    api_client.force_authenticate(user=user)
    res = api_client.post("/api/v1/auth/resend-verification/")
    assert res.status_code == 200
    token_obj = EmailVerificationToken.objects.get(user=user)
    confirm = api_client.post(
        "/api/v1/auth/verify-email/", {"token": token_obj.token}, format="json"
    )
    assert confirm.status_code == 200
    user.refresh_from_db()
    assert user.is_email_verified is True
