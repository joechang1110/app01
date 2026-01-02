"""
Pydantic schemas for query-related requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Any, Optional


class QueryRequest(BaseModel):
    """Schema for SQL query execution request."""

    connection_id: int = Field(..., description="Database connection ID")
    sql: str = Field(..., min_length=1, description="SQL query to execute")
    add_limit: bool = Field(default=True, description="Whether to automatically add LIMIT clause")

    class Config:
        json_schema_extra = {
            "example": {
                "connection_id": 1,
                "sql": "SELECT * FROM users WHERE active = true",
                "add_limit": True
            }
        }


class QueryResponse(BaseModel):
    """Schema for query execution result."""

    columns: list[str] = Field(..., description="Column names")
    rows: list[dict[str, Any]] = Field(..., description="Result rows as dictionaries")
    row_count: int = Field(..., description="Number of rows returned")
    execution_time_ms: int = Field(..., description="Query execution time in milliseconds")
    sql_executed: Optional[str] = Field(None, description="The actual SQL executed (with LIMIT if added)")

    class Config:
        json_schema_extra = {
            "example": {
                "columns": ["id", "name", "email"],
                "rows": [
                    {"id": 1, "name": "John Doe", "email": "john@example.com"},
                    {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}
                ],
                "row_count": 2,
                "execution_time_ms": 45,
                "sql_executed": "SELECT * FROM users WHERE active = true LIMIT 1000"
            }
        }


class ValidationRequest(BaseModel):
    """Schema for SQL validation request."""

    sql: str = Field(..., min_length=1, description="SQL query to validate")

    class Config:
        json_schema_extra = {
            "example": {
                "sql": "SELECT * FROM users"
            }
        }


class ValidationResponse(BaseModel):
    """Schema for SQL validation result."""

    is_valid: bool = Field(..., description="Whether SQL is valid")
    errors: list[str] = Field(default_factory=list, description="Validation errors")
    warnings: list[str] = Field(default_factory=list, description="Validation warnings")
    modified_sql: Optional[str] = Field(None, description="SQL with LIMIT added if applicable")

    class Config:
        json_schema_extra = {
            "example": {
                "is_valid": True,
                "errors": [],
                "warnings": ["LIMIT clause added automatically"],
                "modified_sql": "SELECT * FROM users LIMIT 1000"
            }
        }


class NLQueryRequest(BaseModel):
    """Schema for natural language query generation request."""

    connection_id: int = Field(..., description="Database connection ID")
    natural_language: str = Field(..., min_length=1, description="Natural language query")
    use_schema: bool = Field(default=True, description="Whether to include schema context")

    class Config:
        json_schema_extra = {
            "example": {
                "connection_id": 1,
                "natural_language": "Show me all active users who registered in the last 30 days",
                "use_schema": True
            }
        }


class NLQueryResponse(BaseModel):
    """Schema for natural language query generation result."""

    sql: str = Field(..., description="Generated SQL query")
    explanation: str = Field(..., description="Explanation of the generated query")
    confidence: Optional[str] = Field(None, description="Confidence level (high, medium, low)")

    class Config:
        json_schema_extra = {
            "example": {
                "sql": "SELECT * FROM users WHERE active = true AND created_at >= NOW() - INTERVAL '30 days'",
                "explanation": "This query selects all columns from the users table where the active flag is true and the created_at timestamp is within the last 30 days.",
                "confidence": "high"
            }
        }
