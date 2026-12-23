from datetime import timedelta

import pyotp
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone
from rest_framework import parsers, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.models import (
    EmailVerificationToken,
    LoginHistory,
    PasswordResetToken,
    User,
    UserSession,
)
from apps.accounts.serializers import (
    AdminUserManageSerializer,
    ChangePasswordSerializer,
    EmailVerifySerializer,
    LoginHistorySerializer,
    LoginSerializer,
    MFAVerifySerializer,
    PasswordResetConfirmSerializer,
    PasswordResetRequestSerializer,
    RegisterSerializer,
    UserProfileSerializer,
    UserSessionSerializer,
)
from apps.audit.services import AuditService
from apps.rbac.permissions import HasPermission


def _get_client_ip(request) -> str | None:
    xff = request.META.get("HTTP_X_FORWARDED_FOR")
    if xff:
        return xff.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        token_obj = EmailVerificationToken.objects.create(
            user=user,
            expires_at=timezone.now() + timedelta(hours=24),
        )
        verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token_obj.token}"
        send_mail(
            subject="Verify your MeetingMind email",
            message=f"Welcome to MeetingMind! Verify your email: {verify_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email],
            fail_silently=True,
        )

        AuditService.log(
            actor=user,
            action="user.registered",
            resource_type="User",
            resource_id=str(user.id),
            ip_address=_get_client_ip(request),
            metadata={"email": user.email},
        )

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserProfileSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "verification_token": token_obj.token if settings.DEBUG else None,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ip = _get_client_ip(request)
        ua = request.META.get("HTTP_USER_AGENT", "")
        email_attempted = str(request.data.get("email", "")).lower().strip()

        serializer = LoginSerializer(data=request.data, context={"request": request})
        if not serializer.is_valid():
            LoginHistory.objects.create(
                user=User.objects.filter(email=email_attempted).first(),
                email_attempted=email_attempted or "unknown@invalid.local",
                ip_address=ip,
                user_agent=ua,
                success=False,
                failure_reason="Invalid credentials or inactive account",
            )
            AuditService.log(
                actor=None,
                action="auth.login_failed",
                resource_type="User",
                resource_id=email_attempted,
                ip_address=ip,
                metadata={"email": email_attempted},
            )
            return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

        user = serializer.validated_data["user"]
        mfa_code = serializer.validated_data.get("mfa_code", "")

        if user.mfa_enabled:
            if not mfa_code:
                return Response(
                    {"mfa_required": True, "detail": "Multi-factor authentication code required."},
                    status=status.HTTP_202_ACCEPTED,
                )
            totp = pyotp.TOTP(user.mfa_secret)
            if not totp.verify(mfa_code, valid_window=1):
                LoginHistory.objects.create(
                    user=user,
                    email_attempted=user.email,
                    ip_address=ip,
                    user_agent=ua,
                    success=False,
                    failure_reason="Invalid MFA code",
                )
                return Response(
                    {"detail": "Invalid MFA verification code."},
                    status=status.HTTP_401_UNAUTHORIZED,
                )

        user.last_login = timezone.now()
        user.last_login_ip = ip
        user.save(update_fields=["last_login", "last_login_ip", "updated_at"])

        session = UserSession.objects.create(
            user=user,
            ip_address=ip,
            user_agent=ua,
            device_name=(ua[:100] if ua else "Web Browser"),
        )
        LoginHistory.objects.create(
            user=user,
            email_attempted=user.email,
            ip_address=ip,
            user_agent=ua,
            success=True,
        )
        AuditService.log(
            actor=user,
            action="auth.login_success",
            resource_type="User",
            resource_id=str(user.id),
            ip_address=ip,
        )

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": UserProfileSerializer(user).data,
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "session_id": str(session.id),
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        session_id = request.data.get("session_id")
        if session_id:
            UserSession.objects.filter(id=session_id, user=request.user).update(
                is_active=False, revoked_at=timezone.now()
            )
        AuditService.log(
            actor=request.user,
            action="auth.logout",
            resource_type="User",
            resource_id=str(request.user.id),
            ip_address=_get_client_ip(request),
        )
        return Response({"detail": "Logged out successfully."}, status=status.HTTP_200_OK)


class TokenRefreshCustomView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


class EmailVerifyView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = EmailVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj = EmailVerificationToken.objects.filter(
            token=serializer.validated_data["token"]
        ).select_related("user").first()
        if not token_obj or not token_obj.is_valid:
            return Response(
                {"detail": "Invalid or expired verification token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        token_obj.used_at = timezone.now()
        token_obj.save(update_fields=["used_at", "updated_at"])
        token_obj.user.is_email_verified = True
        token_obj.user.save(update_fields=["is_email_verified", "updated_at"])
        return Response({"detail": "Email verified successfully."})


class ResendVerificationView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        if request.user.is_email_verified:
            return Response({"detail": "Email is already verified."})
        token_obj = EmailVerificationToken.objects.create(
            user=request.user,
            expires_at=timezone.now() + timedelta(hours=24),
        )
        verify_url = f"{settings.FRONTEND_URL}/verify-email?token={token_obj.token}"
        send_mail(
            subject="Verify your MeetingMind email",
            message=f"Verify your email: {verify_url}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[request.user.email],
            fail_silently=True,
        )
        return Response(
            {
                "detail": "Verification email sent.",
                "verification_token": token_obj.token if settings.DEBUG else None,
            }
        )


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"].lower().strip()
        user = User.objects.filter(email=email, is_active=True).first()
        reset_token = None
        if user:
            token_obj = PasswordResetToken.objects.create(
                user=user,
                expires_at=timezone.now() + timedelta(hours=2),
            )
            reset_token = token_obj.token
            reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token_obj.token}"
            send_mail(
                subject="MeetingMind Password Reset",
                message=f"Reset your password: {reset_url}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=True,
            )
        payload = {"detail": "If that email exists, password reset instructions have been sent."}
        if settings.DEBUG and reset_token:
            payload["reset_token"] = reset_token
        return Response(payload, status=status.HTTP_200_OK)


class PasswordResetConfirmView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj = PasswordResetToken.objects.filter(
            token=serializer.validated_data["token"]
        ).select_related("user").first()
        if not token_obj or not token_obj.is_valid:
            return Response(
                {"detail": "Invalid or expired password reset token."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = token_obj.user
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        token_obj.used_at = timezone.now()
        token_obj.save(update_fields=["used_at", "updated_at"])
        AuditService.log(
            actor=user,
            action="auth.password_reset",
            resource_type="User",
            resource_id=str(user.id),
            ip_address=_get_client_ip(request),
        )
        return Response({"detail": "Password has been reset successfully."})


class ProfileView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response(UserProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = UserProfileSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class AvatarUploadView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [parsers.MultiPartParser, parsers.FormParser]

    def post(self, request):
        avatar = request.FILES.get("avatar")
        if not avatar:
            return Response({"detail": "No avatar file provided."}, status=status.HTTP_400_BAD_REQUEST)
        if avatar.size > 5 * 1024 * 1024:
            return Response({"detail": "Avatar must be smaller than 5 MB."}, status=status.HTTP_400_BAD_REQUEST)
        request.user.avatar = avatar
        request.user.save(update_fields=["avatar", "updated_at"])
        return Response(UserProfileSerializer(request.user).data)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data["new_password"])
        request.user.save(update_fields=["password", "updated_at"])
        AuditService.log(
            actor=request.user,
            action="auth.password_changed",
            resource_type="User",
            resource_id=str(request.user.id),
            ip_address=_get_client_ip(request),
        )
        return Response({"detail": "Password updated successfully."})


class MFASetupView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        secret = pyotp.random_base32()
        request.user.mfa_secret = secret
        request.user.save(update_fields=["mfa_secret", "updated_at"])
        uri = pyotp.TOTP(secret).provisioning_uri(
            name=request.user.email, issuer_name="MeetingMind"
        )
        return Response({"secret": secret, "provisioning_uri": uri})


class MFAEnableView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = MFAVerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not request.user.mfa_secret:
            return Response({"detail": "Run MFA setup first."}, status=status.HTTP_400_BAD_REQUEST)
        totp = pyotp.TOTP(request.user.mfa_secret)
        if not totp.verify(serializer.validated_data["code"], valid_window=1):
            return Response({"detail": "Invalid MFA code."}, status=status.HTTP_400_BAD_REQUEST)
        request.user.mfa_enabled = True
        request.user.save(update_fields=["mfa_enabled", "updated_at"])
        return Response({"detail": "MFA enabled successfully.", "mfa_enabled": True})


class MFADisableView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        request.user.mfa_enabled = False
        request.user.mfa_secret = ""
        request.user.save(update_fields=["mfa_enabled", "mfa_secret", "updated_at"])
        return Response({"detail": "MFA disabled.", "mfa_enabled": False})


class ActiveSessionsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        sessions = UserSession.objects.filter(user=request.user, is_active=True)
        return Response(UserSessionSerializer(sessions, many=True).data)


class RevokeSessionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, session_id):
        session = UserSession.objects.filter(id=session_id, user=request.user).first()
        if not session:
            return Response({"detail": "Session not found."}, status=status.HTTP_404_NOT_FOUND)
        session.revoke()
        return Response({"detail": "Session revoked."})


class LoginHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        history = LoginHistory.objects.filter(user=request.user)[:50]
        return Response(LoginHistorySerializer(history, many=True).data)


class AdminUserViewSet(viewsets.ModelViewSet):
    """Super Admin user management endpoint."""

    queryset = User.objects.all()
    serializer_class = AdminUserManageSerializer
    permission_classes = [permissions.IsAuthenticated, HasPermission]
    required_permission = "user.manage"
    filterset_fields = ["is_active", "is_email_verified", "mfa_enabled"]
    search_fields = ["email", "first_name", "last_name", "job_title"]

    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response(
                {"detail": "You cannot deactivate your own account."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.deactivate()
        UserSession.objects.filter(user=user, is_active=True).update(
            is_active=False, revoked_at=timezone.now()
        )
        AuditService.log(
            actor=request.user,
            action="user.deactivated",
            resource_type="User",
            resource_id=str(user.id),
            ip_address=_get_client_ip(request),
        )
        return Response(AdminUserManageSerializer(user).data)

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        user = self.get_object()
        user.activate()
        AuditService.log(
            actor=request.user,
            action="user.activated",
            resource_type="User",
            resource_id=str(user.id),
            ip_address=_get_client_ip(request),
        )
        return Response(AdminUserManageSerializer(user).data)
