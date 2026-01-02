"""
Pydantic schemas for database metadata.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class ColumnInfo(BaseModel):
    """Schema for database column information."""

    name: str = Field(..., description="Column name")
    data_type: str = Field(..., description="Column data type")
    is_nullable: bool = Field(..., description="Whether column accepts NULL values")
    default_value: Optional[str] = Field(None, description="Default value for column")
    is_primary_key: bool = Field(default=False, description="Whether column is part of primary key")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "user_id",
                "data_type": "integer",
                "is_nullable": False,
                "default_value": None,
                "is_primary_key": True
            }
        }


class TableInfo(BaseModel):
    """Schema for database table/view information."""

    name: str = Field(..., description="Table or view name")
    schema: str = Field(default="public", description="Schema name")
    table_type: str = Field(..., description="Type: table or view")
    columns: list[ColumnInfo] = Field(..., description="List of columns")
    row_count: Optional[int] = Field(None, description="Approximate row count (for tables)")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "users",
                "schema": "public",
                "table_type": "table",
                "columns": [
                    {
                        "name": "id",
                        "data_type": "integer",
                        "is_nullable": False,
                        "default_value": None,
                        "is_primary_key": True
                    }
                ],
                "row_count": 1500
            }
        }


class SchemaInfo(BaseModel):
    """Schema for complete database schema information."""

    tables: list[TableInfo] = Field(default_factory=list, description="List of tables")
    views: list[TableInfo] = Field(default_factory=list, description="List of views")
    total_tables: int = Field(..., description="Total number of tables")
    total_views: int = Field(..., description="Total number of views")

    class Config:
        json_schema_extra = {
            "example": {
                "tables": [],
                "views": [],
                "total_tables": 10,
                "total_views": 2
            }
        }


class MetadataResponse(BaseModel):
    """Schema for metadata response."""

    connection_id: int
    schema: SchemaInfo
    extracted_at: datetime

    class Config:
        json_schema_extra = {
            "example": {
                "connection_id": 1,
                "schema": {
                    "tables": [],
                    "views": [],
                    "total_tables": 10,
                    "total_views": 2
                },
                "extracted_at": "2026-01-02T10:30:00"
            }
        }
