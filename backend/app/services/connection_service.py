"""
Service layer for database connection management.
Handles connection creation, testing, and deletion.
"""

import time
import psycopg2
from sqlalchemy.orm import Session
from typing import Optional

from app.models.connection import Connection
from app.schemas.connection import ConnectionCreate, ConnectionTestResponse
from app.utils.encryption import encryption_service
from app.utils.errors import DatabaseConnectionError


def build_postgresql_url(data: ConnectionCreate) -> str:
    """
    Build PostgreSQL connection URL from connection parameters.

    Args:
        data: Connection creation data

    Returns:
        PostgreSQL connection URL string
    """
    return f"postgresql://{data.username}:{data.password}@{data.host}:{data.port}/{data.database}"


def add_connection(db: Session, data: ConnectionCreate) -> Connection:
    """
    Create a new database connection.

    Args:
        db: Database session
        data: Connection creation data

    Returns:
        Created Connection object

    Raises:
        DatabaseConnectionError: If connection URL encryption fails
    """
    # Build connection URL
    connection_url = build_postgresql_url(data)

    # Encrypt connection URL
    try:
        encrypted_url = encryption_service.encrypt(connection_url)
    except Exception as e:
        raise DatabaseConnectionError(f"Failed to encrypt connection URL: {e}")

    # Create connection record
    connection = Connection(
        name=data.name,
        connection_url=encrypted_url,
        db_type=data.db_type
    )

    db.add(connection)
    db.commit()
    db.refresh(connection)

    return connection


def list_connections(db: Session) -> list[Connection]:
    """
    List all database connections.

    Args:
        db: Database session

    Returns:
        List of Connection objects
    """
    return db.query(Connection).order_by(Connection.created_at.desc()).all()


def get_connection(db: Session, connection_id: int) -> Optional[Connection]:
    """
    Get a single connection by ID.

    Args:
        db: Database session
        connection_id: Connection ID

    Returns:
        Connection object or None if not found
    """
    return db.query(Connection).filter(Connection.id == connection_id).first()


def delete_connection(db: Session, connection_id: int) -> bool:
    """
    Delete a database connection.

    Args:
        db: Database session
        connection_id: Connection ID

    Returns:
        True if deleted, False if not found
    """
    connection = get_connection(db, connection_id)
    if not connection:
        return False

    db.delete(connection)
    db.commit()
    return True


def test_connection(db: Session, connection_id: int) -> ConnectionTestResponse:
    """
    Test a database connection.

    Args:
        db: Database session
        connection_id: Connection ID

    Returns:
        ConnectionTestResponse with test results

    Raises:
        DatabaseConnectionError: If connection not found
    """
    # Get connection
    connection = get_connection(db, connection_id)
    if not connection:
        raise DatabaseConnectionError("Connection not found")

    # Decrypt connection URL
    try:
        connection_url = encryption_service.decrypt(connection.connection_url)
    except Exception as e:
        return ConnectionTestResponse(
            success=False,
            message=f"Failed to decrypt connection URL: {e}",
            latency_ms=None
        )

    # Parse URL to get connection parameters
    # Format: postgresql://username:password@host:port/database
    try:
        # Remove protocol
        url_without_protocol = connection_url.replace("postgresql://", "")

        # Split credentials and host
        credentials, host_part = url_without_protocol.split("@")
        username, password = credentials.split(":")

        # Split host and database
        host_port, database = host_part.split("/")
        host, port = host_port.split(":") if ":" in host_port else (host_port, "5432")

        # Attempt connection
        start_time = time.time()
        conn = psycopg2.connect(
            host=host,
            port=int(port),
            database=database,
            user=username,
            password=password,
            connect_timeout=10
        )

        # Execute test query
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        conn.close()

        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)

        return ConnectionTestResponse(
            success=True,
            message="Connection successful",
            latency_ms=latency_ms
        )

    except psycopg2.OperationalError as e:
        return ConnectionTestResponse(
            success=False,
            message=f"Connection failed: {str(e)}",
            latency_ms=None
        )
    except Exception as e:
        return ConnectionTestResponse(
            success=False,
            message=f"Unexpected error: {str(e)}",
            latency_ms=None
        )
