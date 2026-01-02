"""
Pydantic schemas for connection-related requests and responses.
"""

from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional


class ConnectionCreate(BaseModel):
    """Schema for creating a new database connection."""

    name: str = Field(..., min_length=1, max_length=100, description="Display name for the connection")
    host: str = Field(..., min_length=1, description="Database host address")
    port: int = Field(default=5432, ge=1, le=65535, description="Database port")
    database: str = Field(..., min_length=1, description="Database name")
    username: str = Field(..., min_length=1, description="Database username")
    password: str = Field(..., min_length=1, description="Database password")
    db_type: str = Field(default="postgresql", description="Database type")

    @validator("db_type")
    def validate_db_type(cls, v):
        """Ensure only PostgreSQL is supported in MVP."""
        if v.lower() != "postgresql":
            raise ValueError("Only PostgreSQL is supported in this version")
        return v.lower()

    class Config:
        json_schema_extra = {
            "example": {
                "name": "Production DB",
                "host": "localhost",
                "port": 5432,
                "database": "mydb",
                "username": "postgres",
                "password": "secret123",
                "db_type": "postgresql"
            }
        }


class ConnectionResponse(BaseModel):
    """Schema for connection response (without sensitive data)."""

    id: int
    name: str
    db_type: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "name": "Production DB",
                "db_type": "postgresql",
                "created_at": "2026-01-02T10:30:00",
                "updated_at": "2026-01-02T10:30:00"
            }
        }


class ConnectionList(BaseModel):
    """Schema for list of connections."""

    connections: list[ConnectionResponse]
    total: int

    class Config:
        json_schema_extra = {
            "example": {
                "connections": [
                    {
                        "id": 1,
                        "name": "Production DB",
                        "db_type": "postgresql",
                        "created_at": "2026-01-02T10:30:00",
                        "updated_at": "2026-01-02T10:30:00"
                    }
                ],
                "total": 1
            }
        }


class ConnectionTestResponse(BaseModel):
    """Schema for connection test result."""

    success: bool
    message: str
    latency_ms: Optional[int] = None

    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "Connection successful",
                "latency_ms": 45
            }
        }
