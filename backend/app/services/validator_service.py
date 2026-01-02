"""
Service layer for SQL validation and safety checks.
Uses sqlglot for parsing and validation.
"""

import sqlglot
from sqlglot import exp
from typing import Optional

from app.config import settings
from app.utils.errors import ValidationError, UnsafeQueryError


# Forbidden SQL operations (non-SELECT statements)
FORBIDDEN_OPERATIONS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
    "TRUNCATE", "GRANT", "REVOKE", "MERGE", "REPLACE"
}


def parse_sql(sql: str) -> dict:
    """
    Parse SQL using sqlglot.

    Args:
        sql: SQL query string

    Returns:
        Dict with parsed AST and any errors

    Raises:
        ValidationError: If SQL parsing fails
    """
    try:
        # Parse SQL with PostgreSQL dialect
        parsed = sqlglot.parse_one(sql, read="postgres")
        return {
            "success": True,
            "parsed": parsed,
            "errors": []
        }
    except sqlglot.errors.ParseError as e:
        raise ValidationError(f"SQL parsing error: {e}", errors=[str(e)])
    except Exception as e:
        raise ValidationError(f"Unexpected parsing error: {e}", errors=[str(e)])


def is_select_only(sql: str) -> tuple[bool, list[str]]:
    """
    Check if SQL contains only SELECT statements.

    Args:
        sql: SQL query string

    Returns:
        Tuple of (is_valid, list of forbidden operations found)
    """
    try:
        # Parse SQL
        parsed = sqlglot.parse_one(sql, read="postgres")

        # Check if root is SELECT
        if not isinstance(parsed, exp.Select):
            # Check for other statement types
            forbidden_found = []

            # Check for common DML/DDL operations
            for op in FORBIDDEN_OPERATIONS:
                if op.lower() in sql.lower():
                    forbidden_found.append(op)

            if forbidden_found:
                return False, forbidden_found

            # If it's not SELECT and we found forbidden ops, it's invalid
            if not isinstance(parsed, exp.Select):
                return False, ["Non-SELECT statement"]

        # Check for subqueries that might contain forbidden operations
        for node in parsed.walk():
            node_type = type(node).__name__.upper()

            # Check if any forbidden operation nodes exist
            if node_type in FORBIDDEN_OPERATIONS:
                return False, [node_type]

            # Check for INSERT, UPDATE, DELETE nodes
            if isinstance(node, (exp.Insert, exp.Update, exp.Delete, exp.Drop, exp.Create)):
                return False, [type(node).__name__.upper()]

        return True, []

    except Exception as e:
        raise ValidationError(f"Validation error: {e}")


def add_limit(sql: str, limit: int = None) -> tuple[str, bool]:
    """
    Add LIMIT clause to SQL if not present.

    Args:
        sql: SQL query string
        limit: Limit value (defaults to settings.default_query_limit)

    Returns:
        Tuple of (modified SQL, whether LIMIT was added)
    """
    if limit is None:
        limit = settings.default_query_limit

    try:
        # Parse SQL
        parsed = sqlglot.parse_one(sql, read="postgres")

        # Check if LIMIT already exists
        if parsed.args.get("limit"):
            return sql, False

        # Add LIMIT clause
        parsed = parsed.limit(limit)

        # Generate SQL with LIMIT
        modified_sql = parsed.sql(dialect="postgres")

        return modified_sql, True

    except Exception as e:
        # If parsing fails, try simple string append
        # This is a fallback and should rarely happen
        if "LIMIT" not in sql.upper():
            return f"{sql.rstrip(';')} LIMIT {limit}", True
        return sql, False


def validate_query(sql: str, add_limit_clause: bool = True) -> dict:
    """
    Comprehensive query validation.

    Args:
        sql: SQL query string
        add_limit_clause: Whether to add LIMIT clause if missing

    Returns:
        Dict with validation results

    Raises:
        ValidationError: If SQL is invalid
        UnsafeQueryError: If SQL contains forbidden operations
    """
    errors = []
    warnings = []
    modified_sql = sql

    # Step 1: Parse SQL
    try:
        parse_result = parse_sql(sql)
    except ValidationError as e:
        errors.extend(e.errors)
        return {
            "is_valid": False,
            "errors": errors,
            "warnings": warnings,
            "modified_sql": None
        }

    # Step 2: Check for SELECT-only
    try:
        is_safe, forbidden_ops = is_select_only(sql)
        if not is_safe:
            raise UnsafeQueryError(
                "Query contains forbidden operations. Only SELECT statements are allowed.",
                forbidden_operations=forbidden_ops
            )
    except UnsafeQueryError as e:
        errors.append(f"Unsafe query: {e.message}")
        errors.extend([f"Forbidden operation: {op}" for op in e.forbidden_operations])
        return {
            "is_valid": False,
            "errors": errors,
            "warnings": warnings,
            "modified_sql": None
        }

    # Step 3: Add LIMIT if requested
    if add_limit_clause:
        try:
            modified_sql, limit_added = add_limit(sql)
            if limit_added:
                warnings.append(f"LIMIT {settings.default_query_limit} added automatically")
        except Exception as e:
            warnings.append(f"Could not add LIMIT clause: {e}")

    # Validation successful
    return {
        "is_valid": True,
        "errors": [],
        "warnings": warnings,
        "modified_sql": modified_sql
    }
