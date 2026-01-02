"""
API routes for database metadata management.
"""

import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.metadata import MetadataResponse, SchemaInfo
from app.services import metadata_service
from app.utils.errors import MetadataExtractionError, DatabaseConnectionError

router = APIRouter(prefix="/connections", tags=["metadata"])


@router.get("/{connection_id}/schema", response_model=MetadataResponse)
def get_schema(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """
    Get stored metadata for a connection.

    Args:
        connection_id: Connection ID
        db: Database session

    Returns:
        Metadata with schema information

    Raises:
        HTTPException: If metadata not found
    """
    metadata = metadata_service.get_metadata(db, connection_id)
    if not metadata:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No metadata found for connection {connection_id}. Please refresh schema first."
        )

    # Parse schema JSON
    schema_data = json.loads(metadata.schema_json)

    return MetadataResponse(
        connection_id=metadata.connection_id,
        schema=SchemaInfo(**schema_data),
        extracted_at=metadata.extracted_at
    )


@router.post("/{connection_id}/refresh", response_model=MetadataResponse, status_code=status.HTTP_201_CREATED)
def refresh_schema(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """
    Re-extract and store metadata for a connection.

    Args:
        connection_id: Connection ID
        db: Database session

    Returns:
        Newly extracted metadata

    Raises:
        HTTPException: If extraction fails
    """
    try:
        metadata = metadata_service.transform_and_store_metadata(db, connection_id)

        # Parse schema JSON
        schema_data = json.loads(metadata.schema_json)

        return MetadataResponse(
            connection_id=metadata.connection_id,
            schema=SchemaInfo(**schema_data),
            extracted_at=metadata.extracted_at
        )

    except MetadataExtractionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except DatabaseConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Database connection failed: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to refresh schema: {str(e)}"
        )
