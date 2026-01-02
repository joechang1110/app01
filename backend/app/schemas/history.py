"""
Pydantic schemas for query history.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class HistoryResponse(BaseModel):
    """Schema for single history item."""

    id: int
    connection_id: int
    query_text: str
    query_type: Optional[str] = None
    execution_time_ms: Optional[int] = None
    row_count: Optional[int] = None
    success: bool
    error_message: Optional[str] = None
    executed_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "connection_id": 1,
                "query_text": "SELECT * FROM users LIMIT 100",
                "query_type": "manual",
                "execution_time_ms": 45,
                "row_count": 100,
                "success": True,
                "error_message": None,
                "executed_at": "2026-01-02T10:30:00"
            }
        }


class HistoryListResponse(BaseModel):
    """Schema for paginated history list."""

    items: list[HistoryResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

    class Config:
        json_schema_extra = {
            "example": {
                "items": [],
                "total": 50,
                "page": 1,
                "page_size": 20,
                "total_pages": 3
            }
        }


class HistoryFilters(BaseModel):
    """Schema for history filtering options."""

    connection_id: Optional[int] = Field(None, description="Filter by connection ID")
    success: Optional[bool] = Field(None, description="Filter by success status")
    query_type: Optional[str] = Field(None, description="Filter by query type (manual/generated)")
    start_date: Optional[datetime] = Field(None, description="Filter by start date")
    end_date: Optional[datetime] = Field(None, description="Filter by end date")
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")

    class Config:
        json_schema_extra = {
            "example": {
                "connection_id": 1,
                "success": True,
                "page": 1,
                "page_size": 20
            }
        }
