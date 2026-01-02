# Database Query Tool - Backend API

FastAPI-based backend for querying PostgreSQL databases with natural language support.

## Features

- Database connection management with encrypted storage
- Automatic metadata extraction from PostgreSQL databases
- SQL query validation (SELECT-only enforcement)
- Natural language to SQL conversion using OpenAI GPT-4
- Query execution with timeout protection
- Query history tracking
- Comprehensive error handling and logging

## Tech Stack

- **Framework**: FastAPI
- **Database**: SQLite (for metadata), PostgreSQL (user databases)
- **ORM**: SQLAlchemy
- **SQL Parser**: sqlglot
- **AI/LLM**: OpenAI SDK (GPT-4)
- **Security**: Fernet encryption (cryptography)
- **Package Manager**: uv

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── routes/
│   │       ├── connections.py    # Connection management endpoints
│   │       ├── metadata.py       # Schema metadata endpoints
│   │       ├── query.py          # Query execution endpoints
│   │       └── history.py        # Query history endpoints
│   ├── models/
│   │   ├── connection.py         # Connection model
│   │   ├── metadata.py           # Metadata model
│   │   └── query_history.py      # Query history model
│   ├── schemas/
│   │   ├── connection.py         # Connection schemas
│   │   ├── metadata.py           # Metadata schemas
│   │   ├── query.py              # Query schemas
│   │   └── history.py            # History schemas
│   ├── services/
│   │   ├── connection_service.py # Connection business logic
│   │   ├── metadata_service.py   # Metadata extraction
│   │   ├── llm_service.py        # OpenAI integration
│   │   ├── validator_service.py  # SQL validation
│   │   ├── query_service.py      # Query execution
│   │   └── history_service.py    # History management
│   ├── utils/
│   │   ├── encryption.py         # Encryption utilities
│   │   └── errors.py             # Custom exceptions
│   ├── config.py                 # Configuration
│   ├── database.py               # Database setup
│   └── main.py                   # FastAPI app
├── .env                          # Environment variables
├── pyproject.toml                # Project dependencies
└── app_data.db                   # SQLite database
```

## Setup

### 1. Prerequisites

- Python 3.12+
- uv package manager
- OpenAI API key

### 2. Install Dependencies

```bash
cd backend
uv sync
```

### 3. Configure Environment

Create `.env` file (or use existing):

```bash
# Application
DEBUG=True
LOG_LEVEL=INFO

# Database
DATABASE_URL=sqlite:///./app_data.db

# Security - Encryption key for connection strings
ENCRYPTION_KEY=yzu_DbMzsItJLg5zR2P61WERv1VzdrqlEdNC0QLiW3Y=

# OpenAI API - REPLACE WITH YOUR KEY
OPENAI_API_KEY=sk-your-openai-api-key-here
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.1
OPENAI_MAX_TOKENS=500

# CORS - Frontend origin
CORS_ORIGINS=["http://localhost:5173"]

# Query Settings
QUERY_TIMEOUT_SECONDS=30
DEFAULT_QUERY_LIMIT=1000
```

### 4. Initialize Database

```bash
.venv/bin/python -c "from app.database import init_db; init_db()"
```

### 5. Run Server

```bash
.venv/bin/uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Endpoints

### Health Check

- `GET /` - API info
- `GET /health` - Health check

### Connection Management

- `POST /api/connections` - Create new database connection
- `GET /api/connections` - List all connections
- `GET /api/connections/{id}` - Get single connection
- `DELETE /api/connections/{id}` - Delete connection
- `POST /api/connections/{id}/test` - Test connection

### Metadata

- `GET /api/connections/{id}/schema` - Get stored metadata
- `POST /api/connections/{id}/refresh` - Re-extract metadata

### Query Operations

- `POST /api/query/validate` - Validate SQL without executing
- `POST /api/query/execute` - Execute SQL query
- `POST /api/query/generate` - Generate SQL from natural language

### Query History

- `GET /api/query/history` - List query history (paginated)
- `GET /api/query/history/{id}` - Get single history item
- `DELETE /api/query/history/{id}` - Delete history item

## API Documentation

Interactive API documentation is available at:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Security Features

### Encryption

- Database connection strings are encrypted at rest using Fernet symmetric encryption
- Encryption key must be provided via `ENCRYPTION_KEY` environment variable

### SQL Safety

- Only SELECT statements are allowed
- All other operations (INSERT, UPDATE, DELETE, DROP, etc.) are blocked
- SQL is validated using sqlglot before execution

### Query Protection

- Automatic LIMIT clause addition (default: 1000 rows)
- Query timeout enforcement (default: 30 seconds)
- Connection string validation

## Error Handling

Custom exception hierarchy:

- `DatabaseConnectionError` - Connection failures
- `ValidationError` - SQL syntax/validation errors
- `UnsafeQueryError` - Forbidden SQL operations
- `QueryExecutionError` - Query execution failures
- `TimeoutError` - Query timeouts
- `MetadataExtractionError` - Metadata extraction failures
- `LLMServiceError` - OpenAI API errors

## Development

### Running Tests

```bash
.venv/bin/pytest
```

### Code Quality

```bash
# Format code
.venv/bin/black app/

# Lint
.venv/bin/ruff check app/
```

## Troubleshooting

### Database Connection Issues

- Ensure PostgreSQL is accessible from the server
- Verify connection credentials
- Check network/firewall settings

### OpenAI API Issues

- Verify API key is valid
- Check API quota/rate limits
- Ensure model name is correct (gpt-4, gpt-3.5-turbo, etc.)

### Encryption Errors

- Ensure ENCRYPTION_KEY is a valid Fernet key (44 characters, base64)
- Do not change the key after storing connections (they will be unreadable)

## License

MIT
