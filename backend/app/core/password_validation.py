"""Password strength validation."""
import re
from app.config import settings


def validate_password(password: str) -> tuple[bool, str]:
    """
    Validate password against policy. Returns (valid, error_message).
    """
    if len(password) < settings.password_min_length:
        return False, f"Password must be at least {settings.password_min_length} characters"
    if len(password) > settings.password_max_length:
        return False, f"Password must be at most {settings.password_max_length} characters"
    if settings.password_require_uppercase and not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter"
    if settings.password_require_lowercase and not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter"
    if settings.password_require_digit and not re.search(r"\d", password):
        return False, "Password must contain at least one digit"
    if settings.password_require_special and not re.search(r"[!@#$%^&*()_+\-=\[\]{};':\"\\|,.<>/?]", password):
        return False, "Password must contain at least one special character"
    return True, ""
