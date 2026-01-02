"""
API routes for query history management.
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.schemas.history import HistoryResponse, HistoryListResponse
from app.services import history_service

router = APIRouter(prefix="/query/history", tags=["history"])


@router.get("", response_model=HistoryListResponse)
def list_history(
    connection_id: Optional[int] = Query(None, description="Filter by connection ID"),
    success: Optional[bool] = Query(None, description="Filter by success status"),
    query_type: Optional[str] = Query(None, description="Filter by query type"),
    start_date: Optional[datetime] = Query(None, description="Filter by start date"),
    end_date: Optional[datetime] = Query(None, description="Filter by end date"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    db: Session = Depends(get_db)
):
    """
    List query history with pagination and filters.

    Args:
        connection_id: Filter by connection ID
        success: Filter by success status
        query_type: Filter by query type
        start_date: Filter by start date
        end_date: Filter by end date
        page: Page number
        page_size: Items per page
        db: Database session

    Returns:
        Paginated history list
    """
    result = history_service.get_history(
        db=db,
        connection_id=connection_id,
        success=success,
        query_type=query_type,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size
    )

    return HistoryListResponse(
        items=[HistoryResponse.model_validate(item) for item in result["items"]],
        total=result["total"],
        page=result["page"],
        page_size=result["page_size"],
        total_pages=result["total_pages"]
    )


@router.get("/{history_id}", response_model=HistoryResponse)
def get_history_item(
    history_id: int,
    db: Session = Depends(get_db)
):
    """
    Get a single history item by ID.

    Args:
        history_id: History item ID
        db: Database session

    Returns:
        History item details

    Raises:
        HTTPException: If history item not found
    """
    history = history_service.get_history_item(db, history_id)
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"History item {history_id} not found"
        )
    return HistoryResponse.model_validate(history)


@router.delete("/{history_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_history_item(
    history_id: int,
    db: Session = Depends(get_db)
):
    """
    Delete a history item.

    Args:
        history_id: History item ID
        db: Database session

    Raises:
        HTTPException: If history item not found
    """
    deleted = history_service.delete_history_item(db, history_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"History item {history_id} not found"
        )
