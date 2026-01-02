"""
Custom exception classes for the application.
Provides specific error types for different failure scenarios.
"""


class DatabaseConnectionError(Exception):
    """Raised when database connection fails."""

    def __init__(self, message: str = "Failed to connect to database", details: str = None):
        self.message = message
        self.details = details
        super().__init__(self.message)


class ValidationError(Exception):
    """Raised when validation fails (e.g., invalid SQL syntax)."""

    def __init__(self, message: str = "Validation failed", errors: list[str] = None):
        self.message = message
        self.errors = errors or []
        super().__init__(self.message)


class QueryExecutionError(Exception):
    """Raised when query execution fails."""

    def __init__(self, message: str = "Query execution failed", sql: str = None, details: str = None):
        self.message = message
        self.sql = sql
        self.details = details
        super().__init__(self.message)


class TimeoutError(Exception):
    """Raised when query execution times out."""

    def __init__(self, message: str = "Query execution timed out", timeout_seconds: int = None):
        self.message = message
        self.timeout_seconds = timeout_seconds
        super().__init__(self.message)


class UnsafeQueryError(Exception):
    """Raised when query contains forbidden operations (non-SELECT)."""

    def __init__(self, message: str = "Query contains unsafe operations", forbidden_operations: list[str] = None):
        self.message = message
        self.forbidden_operations = forbidden_operations or []
        super().__init__(self.message)


class MetadataExtractionError(Exception):
    """Raised when metadata extraction fails."""

    def __init__(self, message: str = "Failed to extract database metadata", details: str = None):
        self.message = message
        self.details = details
        super().__init__(self.message)


class LLMServiceError(Exception):
    """Raised when LLM service fails (OpenAI API issues)."""

    def __init__(self, message: str = "LLM service error", details: str = None):
        self.message = message
        self.details = details
        super().__init__(self.message)
