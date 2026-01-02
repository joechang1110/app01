"""
Service layer for database metadata extraction and storage.
Handles schema extraction from PostgreSQL databases.
"""

import json
import psycopg2
from sqlalchemy.orm import Session
from typing import Optional

from app.models.connection import Connection
from app.models.metadata import Metadata
from app.utils.encryption import encryption_service
from app.utils.errors import MetadataExtractionError, DatabaseConnectionError
from app.services.llm_service import llm_service


def parse_connection_url(connection_url: str) -> dict:
    """
    Parse PostgreSQL connection URL into components.

    Args:
        connection_url: PostgreSQL URL (postgresql://user:pass@host:port/db)

    Returns:
        Dict with host, port, database, user, password
    """
    # Remove protocol
    url_without_protocol = connection_url.replace("postgresql://", "")

    # Split credentials and host
    credentials, host_part = url_without_protocol.split("@")
    username, password = credentials.split(":")

    # Split host and database
    host_port, database = host_part.split("/")
    host, port = host_port.split(":") if ":" in host_port else (host_port, "5432")

    return {
        "host": host,
        "port": int(port),
        "database": database,
        "user": username,
        "password": password
    }


def extract_schema(connection: Connection) -> dict:
    """
    Extract raw schema metadata from PostgreSQL database.

    Args:
        connection: Connection object

    Returns:
        Raw schema dict with tables and columns

    Raises:
        MetadataExtractionError: If extraction fails
        DatabaseConnectionError: If connection fails
    """
    try:
        # Decrypt connection URL
        connection_url = encryption_service.decrypt(connection.connection_url)
        conn_params = parse_connection_url(connection_url)

        # Connect to PostgreSQL
        conn = psycopg2.connect(**conn_params, connect_timeout=30)
        cursor = conn.cursor()

        # Query for tables and views
        cursor.execute("""
            SELECT
                table_schema,
                table_name,
                table_type
            FROM information_schema.tables
            WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
            ORDER BY table_schema, table_name
        """)

        tables_raw = cursor.fetchall()

        # Build schema structure
        raw_schema = {"tables": [], "views": []}

        for schema_name, table_name, table_type in tables_raw:
            # Get columns for this table
            cursor.execute("""
                SELECT
                    column_name,
                    data_type,
                    is_nullable,
                    column_default
                FROM information_schema.columns
                WHERE table_schema = %s AND table_name = %s
                ORDER BY ordinal_position
            """, (schema_name, table_name))

            columns_raw = cursor.fetchall()

            # Get primary key columns
            cursor.execute("""
                SELECT a.attname
                FROM pg_index i
                JOIN pg_attribute a ON a.attrelid = i.indrelid AND a.attnum = ANY(i.indkey)
                WHERE i.indrelid = %s::regclass AND i.indisprimary
            """, (f"{schema_name}.{table_name}",))

            pk_columns = {row[0] for row in cursor.fetchall()}

            # Get row count for tables (not views)
            row_count = None
            if table_type == "BASE TABLE":
                try:
                    cursor.execute(f'SELECT COUNT(*) FROM "{schema_name}"."{table_name}"')
                    row_count = cursor.fetchone()[0]
                except:
                    # If count fails, use estimate from pg_class
                    cursor.execute("""
                        SELECT reltuples::bigint
                        FROM pg_class
                        WHERE oid = %s::regclass
                    """, (f"{schema_name}.{table_name}",))
                    result = cursor.fetchone()
                    row_count = int(result[0]) if result else None

            # Build table/view object
            table_obj = {
                "schema": schema_name,
                "name": table_name,
                "table_type": "table" if table_type == "BASE TABLE" else "view",
                "columns": [],
                "row_count": row_count
            }

            # Add columns
            for col_name, data_type, is_nullable, default_value in columns_raw:
                table_obj["columns"].append({
                    "name": col_name,
                    "data_type": data_type,
                    "is_nullable": is_nullable == "YES",
                    "default_value": default_value,
                    "is_primary_key": col_name in pk_columns
                })

            # Add to appropriate list
            if table_obj["table_type"] == "table":
                raw_schema["tables"].append(table_obj)
            else:
                raw_schema["views"].append(table_obj)

        cursor.close()
        conn.close()

        return raw_schema

    except psycopg2.Error as e:
        raise DatabaseConnectionError(f"Database connection error: {e}")
    except Exception as e:
        raise MetadataExtractionError(f"Failed to extract schema: {e}")


def transform_and_store_metadata(db: Session, connection_id: int) -> Metadata:
    """
    Extract, transform, and store database metadata.

    Args:
        db: Database session
        connection_id: Connection ID

    Returns:
        Metadata object

    Raises:
        MetadataExtractionError: If extraction or transformation fails
    """
    # Get connection
    connection = db.query(Connection).filter(Connection.id == connection_id).first()
    if not connection:
        raise MetadataExtractionError(f"Connection {connection_id} not found")

    # Extract raw schema
    raw_schema = extract_schema(connection)

    # Transform with LLM
    try:
        transformed_schema = llm_service.transform_metadata(raw_schema)
    except Exception as e:
        # If LLM transformation fails, use raw schema with basic formatting
        print(f"LLM transformation failed, using raw schema: {e}")
        transformed_schema = {
            "tables": raw_schema.get("tables", []),
            "views": raw_schema.get("views", []),
            "total_tables": len(raw_schema.get("tables", [])),
            "total_views": len(raw_schema.get("views", []))
        }

    # Store metadata
    metadata = Metadata(
        connection_id=connection_id,
        schema_json=json.dumps(transformed_schema)
    )

    db.add(metadata)
    db.commit()
    db.refresh(metadata)

    return metadata


def get_metadata(db: Session, connection_id: int) -> Optional[Metadata]:
    """
    Get latest metadata for a connection.

    Args:
        db: Database session
        connection_id: Connection ID

    Returns:
        Metadata object or None if not found
    """
    return (
        db.query(Metadata)
        .filter(Metadata.connection_id == connection_id)
        .order_by(Metadata.extracted_at.desc())
        .first()
    )
