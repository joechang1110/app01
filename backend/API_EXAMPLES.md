# API Usage Examples

Complete examples for testing all API endpoints using curl.

## Prerequisites

1. Start the backend server:
```bash
cd /home/sporton/joseph/app01/backend
.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

2. Ensure you have a PostgreSQL database to connect to for testing.

## Health Check

### Get API Info
```bash
curl http://localhost:8000/
```

**Response:**
```json
{
  "message": "Database Query Tool API",
  "version": "0.1.0",
  "status": "running"
}
```

### Health Check
```bash
curl http://localhost:8000/health
```

**Response:**
```json
{
  "status": "healthy"
}
```

## Connection Management

### 1. Create a Database Connection

```bash
curl -X POST http://localhost:8000/api/connections \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My PostgreSQL DB",
    "host": "localhost",
    "port": 5432,
    "database": "postgres",
    "username": "postgres",
    "password": "yourpassword",
    "db_type": "postgresql"
  }'
```

**Response:**
```json
{
  "id": 1,
  "name": "My PostgreSQL DB",
  "db_type": "postgresql",
  "created_at": "2026-01-02T10:30:00",
  "updated_at": "2026-01-02T10:30:00"
}
```

**Note:** The connection URL is encrypted before storage.

### 2. List All Connections

```bash
curl http://localhost:8000/api/connections
```

**Response:**
```json
{
  "connections": [
    {
      "id": 1,
      "name": "My PostgreSQL DB",
      "db_type": "postgresql",
      "created_at": "2026-01-02T10:30:00",
      "updated_at": "2026-01-02T10:30:00"
    }
  ],
  "total": 1
}
```

### 3. Get Single Connection

```bash
curl http://localhost:8000/api/connections/1
```

**Response:**
```json
{
  "id": 1,
  "name": "My PostgreSQL DB",
  "db_type": "postgresql",
  "created_at": "2026-01-02T10:30:00",
  "updated_at": "2026-01-02T10:30:00"
}
```

### 4. Test Connection

```bash
curl -X POST http://localhost:8000/api/connections/1/test
```

**Response (Success):**
```json
{
  "success": true,
  "message": "Connection successful",
  "latency_ms": 45
}
```

**Response (Failure):**
```json
{
  "success": false,
  "message": "Connection failed: could not connect to server",
  "latency_ms": null
}
```

### 5. Delete Connection

```bash
curl -X DELETE http://localhost:8000/api/connections/1
```

**Response:** 204 No Content

## Metadata Extraction

### 1. Refresh Schema Metadata

Extract schema information from the connected database:

```bash
curl -X POST http://localhost:8000/api/connections/1/refresh
```

**Response:**
```json
{
  "connection_id": 1,
  "schema": {
    "tables": [
      {
        "name": "users",
        "schema": "public",
        "table_type": "table",
        "columns": [
          {
            "name": "id",
            "data_type": "integer",
            "is_nullable": false,
            "default_value": "nextval('users_id_seq'::regclass)",
            "is_primary_key": true
          },
          {
            "name": "username",
            "data_type": "character varying",
            "is_nullable": false,
            "default_value": null,
            "is_primary_key": false
          },
          {
            "name": "email",
            "data_type": "character varying",
            "is_nullable": false,
            "default_value": null,
            "is_primary_key": false
          },
          {
            "name": "created_at",
            "data_type": "timestamp without time zone",
            "is_nullable": true,
            "default_value": "CURRENT_TIMESTAMP",
            "is_primary_key": false
          }
        ],
        "row_count": 1500
      }
    ],
    "views": [],
    "total_tables": 10,
    "total_views": 2
  },
  "extracted_at": "2026-01-02T10:35:00"
}
```

### 2. Get Stored Metadata

Retrieve previously extracted metadata:

```bash
curl http://localhost:8000/api/connections/1/schema
```

**Response:** Same as refresh (returns most recent metadata)

## Query Operations

### 1. Validate SQL (Without Execution)

```bash
curl -X POST http://localhost:8000/api/query/validate \
  -H "Content-Type: application/json" \
  -d '{
    "sql": "SELECT * FROM users WHERE id = 1"
  }'
```

**Response (Valid):**
```json
{
  "is_valid": true,
  "errors": [],
  "warnings": ["LIMIT 1000 added automatically"],
  "modified_sql": "SELECT * FROM users WHERE id = 1 LIMIT 1000"
}
```

**Response (Invalid - Non-SELECT):**
```json
{
  "is_valid": false,
  "errors": [
    "Unsafe query: Query contains forbidden operations. Only SELECT statements are allowed.",
    "Forbidden operation: DELETE"
  ],
  "warnings": [],
  "modified_sql": null
}
```

### 2. Execute SQL Query

```bash
curl -X POST http://localhost:8000/api/query/execute \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": 1,
    "sql": "SELECT id, username, email FROM users LIMIT 5",
    "add_limit": true
  }'
```

**Response:**
```json
{
  "columns": ["id", "username", "email"],
  "rows": [
    {
      "id": 1,
      "username": "john_doe",
      "email": "john@example.com"
    },
    {
      "id": 2,
      "username": "jane_smith",
      "email": "jane@example.com"
    }
  ],
  "row_count": 2,
  "execution_time_ms": 45,
  "sql_executed": "SELECT id, username, email FROM users LIMIT 5"
}
```

### 3. Generate SQL from Natural Language

**Note:** Requires valid OpenAI API key in `.env`

```bash
curl -X POST http://localhost:8000/api/query/generate \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": 1,
    "natural_language": "Show me all users who registered in the last 30 days",
    "use_schema": true
  }'
```

**Response:**
```json
{
  "sql": "SELECT * FROM users WHERE created_at >= NOW() - INTERVAL '30 days'",
  "explanation": "This query selects all columns from the users table where the created_at timestamp is within the last 30 days using PostgreSQL's INTERVAL syntax.",
  "confidence": "high"
}
```

## Query History

### 1. List Query History

Get paginated query history:

```bash
curl "http://localhost:8000/api/query/history?connection_id=1&page=1&page_size=10"
```

**Response:**
```json
{
  "items": [
    {
      "id": 1,
      "connection_id": 1,
      "query_text": "SELECT * FROM users LIMIT 5",
      "query_type": "manual",
      "execution_time_ms": 45,
      "row_count": 5,
      "success": true,
      "error_message": null,
      "executed_at": "2026-01-02T10:40:00"
    },
    {
      "id": 2,
      "connection_id": 1,
      "query_text": "SELECT * FROM users WHERE created_at >= NOW() - INTERVAL '30 days'",
      "query_type": "generated",
      "execution_time_ms": 120,
      "row_count": 50,
      "success": true,
      "error_message": null,
      "executed_at": "2026-01-02T10:38:00"
    }
  ],
  "total": 15,
  "page": 1,
  "page_size": 10,
  "total_pages": 2
}
```

### 2. Filter History by Success Status

```bash
curl "http://localhost:8000/api/query/history?success=true&page=1&page_size=20"
```

### 3. Filter History by Query Type

```bash
curl "http://localhost:8000/api/query/history?query_type=generated&page=1&page_size=20"
```

### 4. Get Single History Item

```bash
curl http://localhost:8000/api/query/history/1
```

**Response:**
```json
{
  "id": 1,
  "connection_id": 1,
  "query_text": "SELECT * FROM users LIMIT 5",
  "query_type": "manual",
  "execution_time_ms": 45,
  "row_count": 5,
  "success": true,
  "error_message": null,
  "executed_at": "2026-01-02T10:40:00"
}
```

### 5. Delete History Item

```bash
curl -X DELETE http://localhost:8000/api/query/history/1
```

**Response:** 204 No Content

## Error Responses

### 404 Not Found
```json
{
  "detail": "Connection 999 not found"
}
```

### 400 Bad Request (Validation Error)
```json
{
  "detail": "Validation error: SQL parsing error: Expected SELECT, got DELETE"
}
```

### 403 Forbidden (Unsafe Query)
```json
{
  "detail": "Unsafe query: Query contains forbidden operations. Only SELECT statements are allowed. Forbidden operations: DELETE"
}
```

### 408 Request Timeout
```json
{
  "detail": "Query timeout: Query timeout after 30 seconds"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Query execution failed: Database error: relation 'nonexistent_table' does not exist"
}
```

### 503 Service Unavailable (LLM Error)
```json
{
  "detail": "LLM service error: OpenAI API request failed"
}
```

## Complete Workflow Example

### Step 1: Add Connection
```bash
curl -X POST http://localhost:8000/api/connections \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test DB",
    "host": "localhost",
    "port": 5432,
    "database": "testdb",
    "username": "testuser",
    "password": "testpass",
    "db_type": "postgresql"
  }'
```

### Step 2: Test Connection
```bash
curl -X POST http://localhost:8000/api/connections/1/test
```

### Step 3: Extract Metadata
```bash
curl -X POST http://localhost:8000/api/connections/1/refresh
```

### Step 4: Generate SQL from NL
```bash
curl -X POST http://localhost:8000/api/query/generate \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": 1,
    "natural_language": "Count how many users we have",
    "use_schema": true
  }'
```

### Step 5: Execute Query
```bash
curl -X POST http://localhost:8000/api/query/execute \
  -H "Content-Type: application/json" \
  -d '{
    "connection_id": 1,
    "sql": "SELECT COUNT(*) as total FROM users",
    "add_limit": false
  }'
```

### Step 6: View History
```bash
curl "http://localhost:8000/api/query/history?connection_id=1&page=1"
```

## Interactive API Documentation

For a complete, interactive API documentation with request/response examples, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

These interfaces allow you to test all endpoints directly from your browser.

## Tips

1. **Connection String Format**: Always use `postgresql://user:password@host:port/database`
2. **LIMIT Enforcement**: Set `add_limit: false` only when you know the result will be small
3. **Query Timeout**: Long queries will timeout after 30 seconds
4. **Schema Context**: Use `use_schema: true` for better NL-to-SQL accuracy
5. **Error Messages**: Check the `detail` field in error responses for debugging

## Security Notes

- Connection strings are encrypted before storage
- Only SELECT statements are allowed
- Queries without LIMIT are automatically limited to 1000 rows
- Query timeout prevents resource exhaustion
- CORS is configured for localhost:5173 (frontend)
