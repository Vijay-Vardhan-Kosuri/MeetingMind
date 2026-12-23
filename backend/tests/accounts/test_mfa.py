import pyotp
import pytest


@pytest.mark.django_db
def test_mfa_setup_and_enable(auth_client):
    client, user = auth_client
    setup = client.post("/api/v1/auth/mfa/setup/")
    assert setup.status_code == 200
    secret = setup.data["secret"]
    code = pyotp.TOTP(secret).now()
    enable = client.post("/api/v1/auth/mfa/enable/", {"code": code}, format="json")
    assert enable.status_code == 200
    user.refresh_from_db()
    assert user.mfa_enabled is True
