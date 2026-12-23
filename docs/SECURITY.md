# Security & Data Privacy

- Passwords hashed with Django's PBKDF2/Argon2 password hashers.
- JWT access/refresh tokens with rotation and blacklisting on logout.
- TOTP Multi-Factor Authentication (`pyotp`) and active session revocation.
- Strict organization-level data isolation across all API endpoints and WebSockets.
- Confidential meeting recordings are stored securely and never used for AI model training (`AI_ALLOW_MODEL_TRAINING=False` by default).
- Immutable audit logs with automatic redaction of sensitive keys.
