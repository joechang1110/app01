"""
Service layer for SQL query execution.
Handles query execution with timeout and result formatting.
"""

import time
import psycopg2
import psycopg2.extras
from decimal import Decimal
from datetime import datetime, date
from sqlalchemy.orm import Session
from typing import Any

from app.models.connection import Connection
from app.models.query_history import QueryHistory
from app.utils.encryption import encryption_service
from app.utils.errors import QueryExecutionError, TimeoutError as QueryTimeoutError
from app.services.validator_service import validate_query
from app.services.metadata_service import parse_connection_url
from app.config import settings


def convert_to_json_serializable(value: Any) -> Any:
    """
    Convert PostgreSQL types to JSON-serializable types.

    Args:
        value: Value to convert

    Returns:
        JSON-serializable value
    """
    if value is None:
        return None
    elif isinstance(value, (datetime, date)):
        return value.isoformat()
    elif isinstance(value, Decimal):
        return float(value)
    elif isinstance(value, bytes):
        return value.decode('utf-8', errors='replace')
    elif isinstance(value, (list, dict)):
        return value
    else:
        return str(value) if not isinstance(value, (int, float, bool, str)) else value


def execute_query(
    connection: Connection,
    sql: str,
    db: Session,
    add_limit: bool = True,
    query_type: str = "manual"
) -> dict:
    """
    Execute SQL query against database.

    Args:
        connection: Database connection object
        sql: SQL query to execute
        db: Database session for history
        add_limit: Whether to add LIMIT clause
        query_type: Type of query ('manual' or 'generated')

    Returns:
        Dict with columns, rows, row_count, execution_time_ms, sql_executed

    Raises:
        QueryExecutionError: If query execution fails
        QueryTimeoutError: If query times out
    """
    start_time = time.time()
    sql_executed = sql
    success = False
    error_message = None

    try:
        # Step 1: Validate query
        validation_result = validate_query(sql, add_limit_clause=add_limit)

        if not validation_result["is_valid"]:
            error_message = "; ".join(validation_result["errors"])
            raise QueryExecutionError(
                f"Query validation failed: {error_message}",
                sql=sql
            )

        # Use modified SQL with LIMIT
        sql_executed = validation_result["modified_sql"]

        # Step 2: Decrypt connection URL
        connection_url = encryption_service.decrypt(connection.connection_url)
        conn_params = parse_connection_url(connection_url)

        # Step 3: Execute query with timeout
        conn = psycopg2.connect(**conn_params, connect_timeout=10)

        # Set statement timeout
        cursor = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
        cursor.execute(f"SET statement_timeout = {settings.query_timeout_seconds * 1000}")

        # Execute query
        cursor.execute(sql_executed)

        # Fetch results
        rows_raw = cursor.fetchall()
        column_names = [desc[0] for desc in cursor.description] if cursor.description else []

        # Convert rows to JSON-serializable format
        rows = []
        for row in rows_raw:
            row_dict = {}
            for col_name in column_names:
                row_dict[col_name] = convert_to_json_serializable(row[col_name])
            rows.append(row_dict)

        cursor.close()
        conn.close()

        # Calculate execution time
        end_time = time.time()
        execution_time_ms = int((end_time - start_time) * 1000)

        success = True

        # Prepare result
        result = {
            "columns": column_names,
            "rows": rows,
            "row_count": len(rows),
            "execution_time_ms": execution_time_ms,
            "sql_executed": sql_executed
        }

        # Save to history
        save_to_history(
            db=db,
            connection_id=connection.id,
            query_text=sql_executed,
            query_type=query_type,
            execution_time_ms=execution_time_ms,
            row_count=len(rows),
            success=True,
            error_message=None
        )

        return result

    except psycopg2.errors.QueryCanceled as e:
        error_message = f"Query timeout after {settings.query_timeout_seconds} seconds"
        save_to_history(
            db=db,
            connection_id=connection.id,
            query_text=sql_executed,
            query_type=query_type,
            execution_time_ms=None,
            row_count=None,
            success=False,
            error_message=error_message
        )
        raise QueryTimeoutError(error_message, timeout_seconds=settings.query_timeout_seconds)

    except psycopg2.Error as e:
        error_message = f"Database error: {str(e)}"
        save_to_history(
            db=db,
            connection_id=connection.id,
            query_text=sql_executed,
            query_type=query_type,
            execution_time_ms=None,
            row_count=None,
            success=False,
            error_message=error_message
        )
        raise QueryExecutionError(error_message, sql=sql_executed, details=str(e))

    except QueryExecutionError:
        # Already a QueryExecutionError, just save to history
        save_to_history(
            db=db,
            connection_id=connection.id,
            query_text=sql_executed,
            query_type=query_type,
            execution_time_ms=None,
            row_count=None,
            success=False,
            error_message=error_message
        )
        raise

    except Exception as e:
        error_message = f"Unexpected error: {str(e)}"
        save_to_history(
            db=db,
            connection_id=connection.id,
            query_text=sql_executed,
            query_type=query_type,
            execution_time_ms=None,
            row_count=None,
            success=False,
            error_message=error_message
        )
        raise QueryExecutionError(error_message, sql=sql_executed)


def save_to_history(
    db: Session,
    connection_id: int,
    query_text: str,
    query_type: str = "manual",
    execution_time_ms: int = None,
    row_count: int = None,
    success: bool = True,
    error_message: str = None
):
    """
    Save query execution to history.

    Args:
        db: Database session
        connection_id: Connection ID
        query_text: SQL query text
        query_type: Type of query ('manual' or 'generated')
        execution_time_ms: Execution time in milliseconds
        row_count: Number of rows returned
        success: Whether query succeeded
        error_message: Error message if failed
    """
    history = QueryHistory(
        connection_id=connection_id,
        query_text=query_text,
        query_type=query_type,
        execution_time_ms=execution_time_ms,
        row_count=row_count,
        success=success,
        error_message=error_message
    )

    db.add(history)
    db.commit()
