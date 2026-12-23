class AIProviderError(Exception):
    """Base error for AI provider failures."""


class AIProviderNotConfiguredError(AIProviderError):
    """Raised when an AI provider lacks required credentials."""


class AIProviderTimeoutError(AIProviderError):
    """Raised when an AI provider request times out."""
