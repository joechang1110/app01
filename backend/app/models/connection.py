"""
Connection model for storing database connection information.
"""

from sqlalchemy import Column, Integer, String, TIMESTAMP, func
from sqlalchemy.orm import relationship
from app.database import Base


class Connection(Base):
    """Database connection model."""

    __tablename__ = "connections"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String, nullable=False)
    connection_url = Column(String, nullable=False)  # Encrypted
    db_type = Column(String, nullable=False, default="postgresql")
    created_at = Column(TIMESTAMP, server_default=func.now(), nullable=False)
    updated_at = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    db_metadata = relationship("Metadata", back_populates="connection", cascade="all, delete-orphan")
    query_history = relationship("QueryHistory", back_populates="connection", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        """String representation of Connection."""
        return f"<Connection(id={self.id}, name='{self.name}', db_type='{self.db_type}')>"
