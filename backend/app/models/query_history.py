"""
Query history model for storing executed queries.
"""

from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base


class QueryHistory(Base):
    """Query history model."""

    __tablename__ = "query_history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    connection_id = Column(Integer, ForeignKey("connections.id", ondelete="CASCADE"), nullable=False, index=True)
    query_text = Column(Text, nullable=False)
    query_type = Column(String, nullable=True)  # 'manual' or 'generated'
    execution_time_ms = Column(Integer, nullable=True)
    row_count = Column(Integer, nullable=True)
    success = Column(Boolean, nullable=False)
    error_message = Column(Text, nullable=True)
    executed_at = Column(TIMESTAMP, server_default=func.now(), nullable=False, index=True)

    # Relationship
    connection = relationship("Connection", back_populates="query_history")

    def __repr__(self) -> str:
        """String representation of QueryHistory."""
        status = "SUCCESS" if self.success else "FAILED"
        return f"<QueryHistory(id={self.id}, connection_id={self.connection_id}, status={status}, executed_at={self.executed_at})>"
