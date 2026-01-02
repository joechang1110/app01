"""
API routes for database connection management.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.connection import (
    ConnectionCreate,
    ConnectionResponse,
    ConnectionList,
    ConnectionTestResponse
)
from app.services import connection_service
from app.utils.errors import DatabaseConnectionError

router = APIRouter(prefix="/connections", tags=["connections"])


@router.post("", response_model=ConnectionResponse, status_code=status.HTTP_201_CREATED)
def create_connection(
    data: ConnectionCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new database connection.

    Args:
        data: Connection creation data
        db: Database session

    Returns:
        Created connection details

    Raises:
        HTTPException: If connection creation fails
    """
    try:
        connection = connection_service.add_connection(db, data)
        return ConnectionResponse.model_validate(connection)
    except DatabaseConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create connection: {str(e)}"
        )


@router.get("", response_model=ConnectionList)
def list_connections(db: Session = Depends(get_db)):
    """
    List all database connections.

    Args:
        db: Database session

    Returns:
        List of connections
    """
    connections = connection_service.list_connections(db)
    return ConnectionList(
        connections=[ConnectionResponse.model_validate(conn) for conn in connections],
        total=len(connections)
    )


@router.get("/{connection_id}", response_model=ConnectionResponse)
def get_connection(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a single connection by ID.

    Args:
        connection_id: Connection ID
        db: Database session

    Returns:
        Connection details

    Raises:
        HTTPException: If connection not found
    """
    connection = connection_service.get_connection(db, connection_id)
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {connection_id} not found"
        )
    return ConnectionResponse.model_validate(connection)


@router.delete("/{connection_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_connection(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a database connection.

    Args:
        connection_id: Connection ID
        db: Database session

    Raises:
        HTTPException: If connection not found
    """
    deleted = connection_service.delete_connection(db, connection_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {connection_id} not found"
        )


@router.post("/{connection_id}/test", response_model=ConnectionTestResponse)
def test_connection(
    connection_id: int,
    db: Session = Depends(get_db)
):
    """
    Test a database connection.

    Args:
        connection_id: Connection ID
        db: Database session

    Returns:
        Connection test result

    Raises:
        HTTPException: If connection not found or test fails
    """
    try:
        result = connection_service.test_connection(db, connection_id)
        return result
    except DatabaseConnectionError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Connection test failed: {str(e)}"
        )
