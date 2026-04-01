"""Database exceptions - never expose internal DB details to clients."""


class DatabaseError(Exception):
    """Raised when a database operation fails. Message is safe for logging, not for client."""

    def __init__(self, message: str = "Database operation failed", *, internal_detail: str | None = None):
        super().__init__(message)
        self.internal_detail = internal_detail  # For logging only, never expose to client
