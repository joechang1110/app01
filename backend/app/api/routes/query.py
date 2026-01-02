"""
API routes for query execution and validation.
"""

import json
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.query import (
    QueryRequest,
    QueryResponse,
    ValidationRequest,
    ValidationResponse,
    NLQueryRequest,
    NLQueryResponse
)
from app.services import query_service, validator_service, metadata_service
from app.services.connection_service import get_connection
from app.services.llm_service import llm_service
from app.utils.errors import (
    QueryExecutionError,
    ValidationError,
    UnsafeQueryError,
    TimeoutError,
    LLMServiceError
)

router = APIRouter(prefix="/query", tags=["query"])


@router.post("/validate", response_model=ValidationResponse)
def validate_sql(data: ValidationRequest):
    """
    Validate SQL query without executing.

    Args:
        data: Validation request with SQL

    Returns:
        Validation result
    """
    try:
        result = validator_service.validate_query(data.sql, add_limit_clause=True)
        return ValidationResponse(**result)
    except (ValidationError, UnsafeQueryError) as e:
        return ValidationResponse(
            is_valid=False,
            errors=[str(e)],
            warnings=[],
            modified_sql=None
        )
    except Exception as e:
        return ValidationResponse(
            is_valid=False,
            errors=[f"Validation error: {str(e)}"],
            warnings=[],
            modified_sql=None
        )


@router.post("/execute", response_model=QueryResponse)
def execute_query(
    data: QueryRequest,
    db: Session = Depends(get_db)
):
    """
    Execute SQL query.

    Args:
        data: Query request with connection_id and SQL
        db: Database session

    Returns:
        Query results

    Raises:
        HTTPException: If query execution fails
    """
    # Get connection
    connection = get_connection(db, data.connection_id)
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {data.connection_id} not found"
        )

    # Execute query
    try:
        result = query_service.execute_query(
            connection=connection,
            sql=data.sql,
            db=db,
            add_limit=data.add_limit,
            query_type="manual"
        )
        return QueryResponse(**result)

    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {e.message}"
        )
    except UnsafeQueryError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Unsafe query: {e.message}. Forbidden operations: {', '.join(e.forbidden_operations)}"
        )
    except TimeoutError as e:
        raise HTTPException(
            status_code=status.HTTP_408_REQUEST_TIMEOUT,
            detail=f"Query timeout: {e.message}"
        )
    except QueryExecutionError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Query execution failed: {e.message}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error: {str(e)}"
        )


@router.post("/generate", response_model=NLQueryResponse)
def generate_sql(
    data: NLQueryRequest,
    db: Session = Depends(get_db)
):
    """
    Generate SQL from natural language.

    Args:
        data: NL query request with connection_id and natural language
        db: Database session

    Returns:
        Generated SQL and explanation

    Raises:
        HTTPException: If generation fails
    """
    # Get connection
    connection = get_connection(db, data.connection_id)
    if not connection:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Connection {data.connection_id} not found"
        )

    # Get schema context if requested
    schema_context = None
    if data.use_schema:
        metadata = metadata_service.get_metadata(db, data.connection_id)
        if metadata:
            schema_context = json.loads(metadata.schema_json)

    # Generate SQL
    try:
        result = llm_service.generate_sql_from_nl(
            nl_query=data.natural_language,
            schema_context=schema_context
        )

        # Validate generated SQL
        validation_result = validator_service.validate_query(result["sql"], add_limit_clause=False)

        if not validation_result["is_valid"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Generated SQL is invalid: {'; '.join(validation_result['errors'])}"
            )

        return NLQueryResponse(
            sql=result["sql"],
            explanation=result.get("explanation", ""),
            confidence=result.get("confidence", "medium")
        )

    except LLMServiceError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"LLM service error: {e.message}"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"SQL generation failed: {str(e)}"
        )
