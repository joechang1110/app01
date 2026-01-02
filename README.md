# Database Query Tool with Natural Language Support

A web-based database query tool that allows users to connect to PostgreSQL databases, explore schemas, and execute queries using traditional SQL or natural language input.

## Features

- 🔌 **Database Connection Management**: Connect to PostgreSQL databases using connection URLs
- 📊 **Schema Explorer**: Automatically extract and browse database schemas (tables, views, columns, relationships)
- 💬 **Natural Language Queries**: Convert plain language questions to SQL using OpenAI
- ✅ **SQL Validation**: Automatically validate queries and enforce read-only operations (SELECT only)
- 🛡️ **Security**: Auto-append LIMIT 1000, prevent destructive queries, encrypt connection strings
- 📝 **Query History**: Save and replay previously executed queries
- 🎨 **Modern UI**: Built with React, Refine, and Ant Design

## Tech Stack

### Backend
- **Python 3.11+** with uv package manager
- **FastAPI** - Modern web framework
- **SQLAlchemy** - ORM for SQLite metadata storage
- **sqlglot** - SQL parser and validator
- **OpenAI API** - Natural language to SQL conversion
- **psycopg2** - PostgreSQL database driver
- **cryptography** - Connection string encryption

### Frontend
- **React 18** with TypeScript
- **Vite** - Build tool and dev server
- **Refine** - Headless framework for CRUD operations
- **Ant Design** - UI component library
- **Tailwind CSS** - Utility-first CSS framework
- **Monaco Editor** - VSCode-quality SQL editor with syntax highlighting

## Project Structure

```
app01/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── main.py      # FastAPI app entry point
│   │   ├── config.py    # Configuration management
│   │   ├── database.py  # SQLite database setup
│   │   ├── models/      # SQLAlchemy models
│   │   ├── schemas/     # Pydantic schemas
│   │   ├── api/routes/  # API endpoints
│   │   ├── services/    # Business logic
│   │   └── utils/       # Utilities (encryption, logging, errors)
│   ├── tests/           # Backend tests
│   ├── pyproject.toml   # Python dependencies
│   └── .env             # Environment variables
├── frontend/            # React TypeScript frontend
│   ├── src/
│   │   ├── App.tsx      # Main app component
│   │   ├── pages/       # Page components
│   │   ├── components/  # Reusable components
│   │   ├── hooks/       # Custom React hooks
│   │   ├── services/    # API client
│   │   └── types/       # TypeScript types
│   ├── package.json     # Node dependencies
│   └── .env.local       # Frontend environment variables
└── README.md            # This file
```

## Prerequisites

- **Python 3.11+**
- **Node.js 18+** and npm
- **uv** - Python package manager ([installation](https://github.com/astral-sh/uv))
- **PostgreSQL** - A PostgreSQL database to connect to (for testing)
- **OpenAI API Key** - For natural language to SQL conversion

## Setup Instructions

### 1. Clone the Repository

```bash
cd /home/sporton/joseph/app01
```

### 2. Backend Setup

#### Install uv (if not already installed)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### Navigate to backend directory

```bash
cd backend
```

#### Install dependencies

```bash
uv sync
```

#### Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and update the following variables:

```env
# REQUIRED: Add your OpenAI API key
OPENAI_API_KEY=sk-your-actual-openai-api-key-here

# Optional: Customize other settings
DATABASE_URL=sqlite:///./app_data.db
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:5173"]
```

**Note**: The `ENCRYPTION_KEY` is already generated in the `.env` file.

### 3. Frontend Setup

#### Navigate to frontend directory

```bash
cd ../frontend
```

#### Install dependencies

```bash
npm install
```

#### Configure environment variables

```bash
cp .env.example .env.local
```

The default configuration should work:

```env
VITE_API_BASE_URL=http://localhost:8000
```

## Running the Application

### Start Backend Server

In the `backend/` directory:

```bash
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend API will be available at:
- **API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Start Frontend Server

In a **separate terminal**, navigate to the `frontend/` directory:

```bash
npm run dev
```

The frontend will be available at:
- **Frontend**: http://localhost:5173

## Usage

### 1. Add a Database Connection

1. Navigate to the "Connections" page
2. Click "Add Connection"
3. Enter:
   - **Connection Name**: A friendly name (e.g., "My PostgreSQL DB")
   - **Connection URL**: PostgreSQL connection string
     - Format: `postgresql://username:password@host:port/database`
     - Example: `postgresql://myuser:mypass@localhost:5432/mydb`
4. Click "Save"

### 2. Explore Database Schema

1. Select a connection from the connections list
2. The schema explorer will show all tables and views
3. Click on a table to see column details, types, and constraints

### 3. Execute SQL Queries

#### Manual SQL
1. Navigate to the "Query Editor" page
2. Write your SQL query in the Monaco editor (with syntax highlighting and autocomplete)
3. Click "Execute" or press `Ctrl+Enter`
4. Results will appear in the table below

#### Natural Language
1. Navigate to the "Query Editor" page
2. Switch to the "Natural Language" tab
3. Type your question in plain language (e.g., "Show all users created in the last month")
4. Click "Generate SQL"
5. Review the generated SQL
6. Click "Execute" to run the query

### 4. View Query History

1. Navigate to the "History" page
2. See all previously executed queries
3. Click on any query to re-run it
4. Filter by connection, date, or success/failure status

## Security Features

- **Read-Only Queries**: Only SELECT statements are allowed (INSERT, UPDATE, DELETE, DROP are blocked)
- **Auto-Limit**: Queries without LIMIT are automatically limited to 1000 rows
- **Connection Encryption**: Database connection strings are encrypted at rest using Fernet
- **Query Validation**: All SQL is parsed and validated using sqlglot before execution
- **Query Timeout**: Maximum execution time of 30 seconds to prevent resource exhaustion

## API Endpoints

### Connections
- `POST /api/connections` - Add a new database connection
- `GET /api/connections` - List all connections
- `DELETE /api/connections/{id}` - Remove a connection
- `GET /api/connections/{id}/schema` - Get schema metadata
- `POST /api/connections/{id}/refresh` - Re-extract metadata

### Query Execution
- `POST /api/query/execute` - Execute a SQL query
- `POST /api/query/generate` - Generate SQL from natural language
- `POST /api/query/validate` - Validate SQL without executing

### Query History
- `GET /api/query/history` - List query history (with pagination and filters)
- `DELETE /api/query/history/{id}` - Delete history entry

## Development

### Backend Development

#### Run tests
```bash
cd backend
uv run pytest
```

#### Format code
```bash
uv run black app/
uv run ruff check app/
```

### Frontend Development

#### Build for production
```bash
cd frontend
npm run build
```

#### Preview production build
```bash
npm run preview
```

#### Lint code
```bash
npm run lint
```

## Troubleshooting

### Backend won't start

1. **Check Python version**: Ensure Python 3.11+ is installed
   ```bash
   python --version
   ```

2. **Check uv installation**:
   ```bash
   uv --version
   ```

3. **Check .env file**: Ensure `OPENAI_API_KEY` and `ENCRYPTION_KEY` are set

4. **Check port 8000**: Ensure port 8000 is not already in use
   ```bash
   lsof -i :8000
   ```

### Frontend won't start

1. **Check Node.js version**: Ensure Node.js 18+ is installed
   ```bash
   node --version
   ```

2. **Clear node_modules and reinstall**:
   ```bash
   rm -rf node_modules package-lock.json
   npm install
   ```

3. **Check port 5173**: Ensure port 5173 is not already in use

### Database connection fails

1. **Check PostgreSQL is running**:
   ```bash
   psql -h host -U username -d database
   ```

2. **Verify connection URL format**: `postgresql://user:password@host:port/database`

3. **Check network access**: Ensure the PostgreSQL server is accessible from your machine

4. **Check PostgreSQL user permissions**: Ensure the user has SELECT permissions

### Natural language queries not working

1. **Verify OpenAI API key**: Check that `OPENAI_API_KEY` in `.env` is valid

2. **Check OpenAI API quota**: Ensure you have remaining API quota

3. **Check backend logs**: Look for errors in the uvicorn console output

## Contributing

This is a learning project. Feel free to fork and experiment!

## License

MIT License

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- UI powered by [Refine](https://refine.dev/) and [Ant Design](https://ant.design/)
- SQL parsing by [sqlglot](https://github.com/tobymao/sqlglot)
- Natural language processing by [OpenAI](https://openai.com/)
