"""
Metadata model for storing database schema information.
"""

from sqlalchemy import Column, Integer, Text, TIMESTAMP, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base


class Metadata(Base):
    """Database metadata model."""

    __tablename__ = "metadata"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    connection_id = Column(Integer, ForeignKey("connections.id", ondelete="CASCADE"), nullable=False, index=True)
    schema_json = Column(Text, nullable=False)  # JSON containing tables, views, columns
    extracted_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)

    # Relationship
    connection = relationship("Connection", back_populates="metadata")

    def __repr__(self) -> str:
        """String representation of Metadata."""
        return f"<Metadata(id={self.id}, connection_id={self.connection_id}, extracted_at={self.extracted_at})>"
