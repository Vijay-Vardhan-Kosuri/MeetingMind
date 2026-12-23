from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts.views import (
    ActiveSessionsView,
    AdminUserViewSet,
    AvatarUploadView,
    ChangePasswordView,
    EmailVerifyView,
    LoginHistoryView,
    LoginView,
    LogoutView,
    MFADisableView,
    MFAEnableView,
    MFASetupView,
    PasswordResetConfirmView,
    PasswordResetRequestView,
    ProfileView,
    RegisterView,
    ResendVerificationView,
    RevokeSessionView,
    TokenRefreshCustomView,
)

router = DefaultRouter()
router.register("users", AdminUserViewSet, basename="admin-users")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("token/refresh/", TokenRefreshCustomView.as_view(), name="auth-token-refresh"),
    path("verify-email/", EmailVerifyView.as_view(), name="auth-verify-email"),
    path("resend-verification/", ResendVerificationView.as_view(), name="auth-resend-verification"),
    path("password-reset/", PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path("password-reset/confirm/", PasswordResetConfirmView.as_view(), name="auth-password-reset-confirm"),
    path("profile/", ProfileView.as_view(), name="auth-profile"),
    path("profile/avatar/", AvatarUploadView.as_view(), name="auth-avatar"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
    path("mfa/setup/", MFASetupView.as_view(), name="auth-mfa-setup"),
    path("mfa/enable/", MFAEnableView.as_view(), name="auth-mfa-enable"),
    path("mfa/disable/", MFADisableView.as_view(), name="auth-mfa-disable"),
    path("sessions/", ActiveSessionsView.as_view(), name="auth-sessions"),
    path("sessions/<uuid:session_id>/revoke/", RevokeSessionView.as_view(), name="auth-session-revoke"),
    path("login-history/", LoginHistoryView.as_view(), name="auth-login-history"),
    path("", include(router.urls)),
]
