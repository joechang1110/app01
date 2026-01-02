"""
Service layer for query history management.
"""

import math
from sqlalchemy.orm import Session
from sqlalchemy import and_
from typing import Optional
from datetime import datetime

from app.models.query_history import QueryHistory


def get_history(
    db: Session,
    connection_id: Optional[int] = None,
    success: Optional[bool] = None,
    query_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    page: int = 1,
    page_size: int = 20
) -> dict:
    """
    Get query history with pagination and filters.

    Args:
        db: Database session
        connection_id: Filter by connection ID
        success: Filter by success status
        query_type: Filter by query type ('manual' or 'generated')
        start_date: Filter by start date
        end_date: Filter by end date
        page: Page number (1-indexed)
        page_size: Items per page

    Returns:
        Dict with items, total, page, page_size, total_pages
    """
    # Build query
    query = db.query(QueryHistory)

    # Apply filters
    filters = []

    if connection_id is not None:
        filters.append(QueryHistory.connection_id == connection_id)

    if success is not None:
        filters.append(QueryHistory.success == success)

    if query_type is not None:
        filters.append(QueryHistory.query_type == query_type)

    if start_date is not None:
        filters.append(QueryHistory.executed_at >= start_date)

    if end_date is not None:
        filters.append(QueryHistory.executed_at <= end_date)

    if filters:
        query = query.filter(and_(*filters))

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * page_size
    items = query.order_by(QueryHistory.executed_at.desc()).offset(offset).limit(page_size).all()

    # Calculate total pages
    total_pages = math.ceil(total / page_size) if total > 0 else 0

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages
    }


def delete_history_item(db: Session, history_id: int) -> bool:
    """
    Delete a single history item.

    Args:
        db: Database session
        history_id: History item ID

    Returns:
        True if deleted, False if not found
    """
    history = db.query(QueryHistory).filter(QueryHistory.id == history_id).first()

    if not history:
        return False

    db.delete(history)
    db.commit()
    return True


def get_history_item(db: Session, history_id: int) -> Optional[QueryHistory]:
    """
    Get a single history item by ID.

    Args:
        db: Database session
        history_id: History item ID

    Returns:
        QueryHistory object or None if not found
    """
    return db.query(QueryHistory).filter(QueryHistory.id == history_id).first()
