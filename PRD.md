# Product Requirements Document (PRD)
## Database Query Tool with Natural Language Support

---

## 1. Product Overview

### 1.1 Product Vision
A web-based database query tool that enables users to connect to databases, explore schema metadata, and execute queries using either traditional SQL or natural language inputs. The tool aims to make database querying accessible to both technical and non-technical users.

### 1.2 Problem Statement
- Database querying requires SQL expertise, creating barriers for non-technical users
- Manually exploring database schemas is time-consuming
- Risk of destructive queries (DELETE, UPDATE, DROP) during data exploration
- Need for a safe, user-friendly interface for database exploration and read-only queries

### 1.3 Target Users
- Data analysts who need quick database insights
- Business users who understand data concepts but not SQL syntax
- Developers who want to explore database schemas efficiently
- Product managers who need to query data for decision-making

---

## 2. Product Objectives

### 2.1 Primary Goals
1. Enable users to connect to databases using connection strings
2. Automatically extract and display database metadata (tables, views, columns)
3. Support both manual SQL input and natural language query generation
4. Ensure query safety by restricting to SELECT statements only
5. Provide clear, tabular visualization of query results

### 2.2 Success Metrics
- Time to first query: < 2 minutes from database connection
- Query success rate: > 95% for valid inputs
- Natural language to SQL accuracy: > 85%
- User satisfaction score: > 4.0/5.0

---

## 3. Functional Requirements

### 3.1 Database Connection Management

#### FR-1.1: Add Database Connection
- **Description**: Users can add a new database by providing a connection URL
- **Input**: Database URL string (e.g., `postgresql://user:password@host:port/database`)
- **Process**:
  1. Validate connection URL format
  2. Attempt connection to database
  3. Store connection string securely in SQLite
  4. Extract metadata upon successful connection
- **Output**: Success/failure notification
- **Error Handling**: Display clear error messages for invalid URLs or connection failures

#### FR-1.2: List Database Connections
- **Description**: Display all saved database connections
- **Output**: List showing database name, type, connection status

#### FR-1.3: Remove Database Connection
- **Description**: Allow users to delete saved database connections
- **Process**: Remove connection and associated metadata from SQLite

### 3.2 Metadata Extraction and Storage

#### FR-2.1: Extract Database Metadata
- **Description**: Retrieve schema information from connected database
- **Data to Extract**:
  - Table names
  - View names
  - Column names and data types
  - Primary keys
  - Foreign key relationships
- **Process**:
  1. Query PostgreSQL system catalogs
  2. Use LLM to transform metadata into structured JSON format
  3. Store in SQLite database for reuse

#### FR-2.2: Display Schema Information
- **Description**: Show database structure to users
- **Output**: Hierarchical view of tables/views with expandable column details
- **Features**:
  - Search/filter tables and views
  - Display column types and constraints
  - Show relationship diagrams (optional enhancement)

### 3.3 SQL Query Execution

#### FR-3.1: Manual SQL Input
- **Description**: Users can write SQL queries directly
- **Interface**: Monaco Editor with:
  - Syntax highlighting
  - Auto-completion for table/column names
  - Query formatting
- **Validation**: Parse query using sqlglot before execution

#### FR-3.2: Natural Language Query Generation
- **Description**: Convert natural language to SQL using LLM
- **Input**: Natural language question (e.g., "Show all users who registered last month")
- **Process**:
  1. Accept natural language input
  2. Pass schema metadata as context to LLM
  3. Generate SQL query using OpenAI SDK
  4. Display generated SQL to user for review
  5. Allow user to modify or execute
- **Output**: Generated SQL query

#### FR-3.3: Query Validation
- **Description**: Ensure all queries meet safety requirements
- **Validation Rules**:
  1. Must parse successfully using sqlglot
  2. Only SELECT statements allowed (no INSERT, UPDATE, DELETE, DROP, ALTER, etc.)
  3. Reject any DDL or DML operations
- **Error Handling**: Return specific error messages for:
  - Syntax errors
  - Forbidden operations
  - Invalid table/column references

#### FR-3.4: Automatic LIMIT Enforcement
- **Description**: Prevent large result sets
- **Rule**: If query lacks LIMIT clause, automatically append `LIMIT 1000`
- **User Notification**: Inform user when LIMIT is auto-applied

#### FR-3.5: Query Execution
- **Description**: Execute validated queries against target database
- **Process**:
  1. Execute query
  2. Capture results
  3. Handle execution errors
- **Timeout**: 30 seconds maximum execution time

### 3.4 Results Display

#### FR-4.1: JSON Result Format
- **Description**: Return query results as JSON
- **Format**:
```json
{
  "columns": ["col1", "col2", "col3"],
  "rows": [
    [val1, val2, val3],
    [val1, val2, val3]
  ],
  "row_count": 100,
  "execution_time_ms": 234
}
```

#### FR-4.2: Table Visualization
- **Description**: Display results in interactive table
- **Features**:
  - Sortable columns
  - Column resizing
  - Pagination
  - Export to CSV (optional)
  - Copy to clipboard (optional)

### 3.5 Query History

#### FR-5.1: Save Query History
- **Description**: Automatically save executed queries
- **Data Stored**:
  - Query text
  - Execution timestamp
  - Database connection used
  - Success/failure status

#### FR-5.2: Access Query History
- **Description**: Users can view and re-run previous queries
- **Features**:
  - Search query history
  - Filter by database/date
  - Re-execute historical queries

---

## 4. Technical Requirements

### 4.1 Backend Architecture

#### Tech Stack
- **Language**: Python (managed with uv)
- **Framework**: FastAPI
- **SQL Parser**: sqlglot
- **LLM Integration**: OpenAI SDK
- **Database**: SQLite (for metadata and application data)
- **Database Driver**: psycopg2 or asyncpg (for PostgreSQL connections)

#### API Endpoints
```
POST   /api/connections              # Add new database connection
GET    /api/connections              # List all connections
DELETE /api/connections/{id}         # Remove connection
GET    /api/connections/{id}/schema  # Get schema metadata
POST   /api/query/execute            # Execute SQL query
POST   /api/query/generate           # Generate SQL from natural language
GET    /api/query/history            # Get query history
```

#### TR-1.1: Connection Pooling
- Implement connection pooling for database connections
- Maximum 5 concurrent connections per database

#### TR-1.2: Security
- Store connection strings encrypted
- Use environment variables for sensitive configuration
- Implement SQL injection prevention via parameterized queries
- Rate limiting on API endpoints

#### TR-1.3: Error Handling
- Structured error responses with error codes
- Detailed logging for debugging
- User-friendly error messages

### 4.2 Frontend Architecture

#### Tech Stack
- **Framework**: React
- **UI Framework**: Refine 5
- **Styling**: Tailwind CSS
- **Component Library**: Ant Design
- **Code Editor**: Monaco Editor

#### Key Components
1. **ConnectionManager**: Manage database connections
2. **SchemaExplorer**: Browse tables and views
3. **QueryEditor**: SQL editor with Monaco
4. **NLQueryInput**: Natural language input interface
5. **ResultsTable**: Display query results
6. **QueryHistory**: Historical query management

#### TR-2.1: Responsive Design
- Mobile-friendly interface
- Tablet and desktop optimized layouts

#### TR-2.2: Performance
- Lazy loading for large result sets
- Virtual scrolling for tables with 1000+ rows
- Debounced API calls for search/filter

### 4.3 LLM Integration

#### TR-3.1: Prompt Engineering
- Structured prompts with schema context
- Include table/column names, types, and relationships
- System prompt to ensure SELECT-only queries
- Few-shot examples for better accuracy

#### TR-3.2: Model Configuration
- Primary model: GPT-4 or GPT-4-turbo
- Fallback: GPT-3.5-turbo for cost optimization
- Temperature: 0.1 (for deterministic SQL generation)
- Max tokens: 500

#### TR-3.3: Error Handling
- Retry logic for API failures
- Fallback to manual SQL input if generation fails
- Display LLM errors to users

### 4.4 Data Storage Schema

#### SQLite Schema

**connections table**:
```sql
CREATE TABLE connections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    connection_url TEXT NOT NULL,
    db_type TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**metadata table**:
```sql
CREATE TABLE metadata (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    connection_id INTEGER NOT NULL,
    schema_json TEXT NOT NULL,  -- JSON containing tables, views, columns
    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (connection_id) REFERENCES connections(id) ON DELETE CASCADE
);
```

**query_history table**:
```sql
CREATE TABLE query_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    connection_id INTEGER NOT NULL,
    query_text TEXT NOT NULL,
    query_type TEXT,  -- 'manual' or 'generated'
    execution_time_ms INTEGER,
    row_count INTEGER,
    success BOOLEAN,
    error_message TEXT,
    executed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (connection_id) REFERENCES connections(id) ON DELETE CASCADE
);
```

---

## 5. User Stories

### Epic 1: Database Connection
**US-1.1**: As a user, I want to add a database connection so that I can query my data
**US-1.2**: As a user, I want to see all my saved connections so that I can select which one to query
**US-1.3**: As a user, I want to remove old connections so that I can keep my workspace organized

### Epic 2: Schema Exploration
**US-2.1**: As a user, I want to see all tables in my database so that I know what data is available
**US-2.2**: As a user, I want to view column details so that I understand the data structure
**US-2.3**: As a user, I want to search for specific tables so that I can quickly find what I need

### Epic 3: Querying
**US-3.1**: As a SQL user, I want to write queries manually so that I have full control
**US-3.2**: As a non-technical user, I want to ask questions in plain English so that I can get data without knowing SQL
**US-3.3**: As a user, I want the system to prevent destructive queries so that I don't accidentally modify data
**US-3.4**: As a user, I want to see query results in a table so that I can easily understand the data

### Epic 4: History and Productivity
**US-4.1**: As a user, I want to see my previous queries so that I can re-run them
**US-4.2**: As a user, I want to copy results so that I can use them in other tools
**US-4.3**: As a user, I want query auto-completion so that I can write SQL faster

---

## 6. Non-Functional Requirements

### 6.1 Performance
- Query execution response time: < 5 seconds for queries returning < 1000 rows
- Metadata extraction: < 30 seconds for databases with < 500 tables
- Page load time: < 2 seconds
- API response time: < 500ms (excluding query execution)

### 6.2 Scalability
- Support up to 50 concurrent users
- Handle databases with up to 1000 tables
- Store up to 10,000 queries in history per user

### 6.3 Security
- Encrypt connection strings at rest
- Use HTTPS for all API communication
- Implement authentication (Phase 2)
- Query timeout to prevent resource exhaustion
- SQL injection prevention via sqlglot parsing

### 6.4 Reliability
- 99.5% uptime
- Automatic reconnection on connection loss
- Graceful error handling with user-friendly messages

### 6.5 Usability
- Intuitive UI requiring no training
- Clear error messages with suggested fixes
- Responsive design for desktop and tablet

### 6.6 Maintainability
- Comprehensive API documentation
- Code coverage > 80%
- Modular architecture for easy feature additions

---

## 7. Constraints and Assumptions

### 7.1 Constraints
- Initial version supports PostgreSQL only
- Read-only queries (SELECT) only
- Maximum 1000 rows per query result
- Single-user application (no authentication in MVP)

### 7.2 Assumptions
- Users have valid database connection credentials
- Users understand basic data concepts (tables, columns, rows)
- OpenAI API is available and responsive
- Target databases are PostgreSQL 12+

---

## 8. Future Enhancements (Out of Scope for MVP)

### Phase 2
- Multi-user support with authentication
- Support for MySQL, SQLite, SQL Server
- Query result visualization (charts, graphs)
- Saved queries/favorites
- Collaborative features (share queries)

### Phase 3
- Query optimization suggestions
- Data export in multiple formats (Excel, Parquet)
- Scheduled queries
- Alert system for specific query results
- AI-powered insights and anomaly detection

---

## 9. Acceptance Criteria

### Minimum Viable Product (MVP)
- [ ] Users can add PostgreSQL database connections
- [ ] System extracts and displays schema metadata (tables, views, columns)
- [ ] Users can write SQL queries in Monaco Editor
- [ ] Users can generate SQL from natural language
- [ ] System validates all queries (SELECT only, proper syntax)
- [ ] System auto-adds LIMIT 1000 if missing
- [ ] Query results display in interactive table
- [ ] Query history is saved and accessible
- [ ] Error messages are clear and actionable
- [ ] Frontend is responsive and works on desktop/tablet

---

## 10. Dependencies

### External Services
- OpenAI API (for natural language processing)
- PostgreSQL database (user-provided)

### Libraries and Frameworks
- Backend: FastAPI, sqlglot, OpenAI SDK, SQLAlchemy, psycopg2/asyncpg
- Frontend: React, Refine 5, Ant Design, Tailwind CSS, Monaco Editor

---

## 11. Risks and Mitigation

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| OpenAI API outage | High | Low | Provide manual SQL fallback; cache common queries |
| LLM generates incorrect SQL | Medium | Medium | Always show generated SQL for user review; validate with sqlglot |
| Large result sets crash frontend | Medium | Medium | Enforce LIMIT 1000; implement pagination; use virtual scrolling |
| Database connection failures | High | Low | Clear error messages; connection retry logic; health checks |
| SQL injection attempts | High | Low | Use sqlglot for parsing; no string concatenation; prepared statements |

---

## 12. Success Criteria

### Launch Criteria
- All MVP acceptance criteria met
- Security audit passed
- Performance benchmarks achieved
- User testing completed with > 4.0/5.0 satisfaction

### Post-Launch Metrics (30 days)
- Daily active users: Target 20+ users
- Average queries per user: > 10
- Query success rate: > 90%
- Natural language query accuracy: > 80%
- Page load time: < 2 seconds (95th percentile)

---

## Appendix A: Technical Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Connection   │  │ Schema       │  │ Query        │      │
│  │ Manager      │  │ Explorer     │  │ Editor       │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ NL Query     │  │ Results      │  │ Query        │      │
│  │ Input        │  │ Table        │  │ History      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└─────────────────────────────────────────────────────────────┘
                            │
                    HTTPS / REST API
                            │
┌─────────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Connection   │  │ Metadata     │  │ Query        │      │
│  │ Service      │  │ Extractor    │  │ Executor     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│  ┌──────────────┐  ┌──────────────┐                         │
│  │ NL to SQL    │  │ SQL          │                         │
│  │ Generator    │  │ Validator    │                         │
│  └──────────────┘  └──────────────┘                         │
└─────────────────────────────────────────────────────────────┘
           │                    │                    │
           │                    │                    │
      ┌────▼────┐         ┌─────▼─────┐       ┌─────▼─────┐
      │ SQLite  │         │  OpenAI   │       │ PostgreSQL│
      │ (App DB)│         │    API    │       │ (User DB) │
      └─────────┘         └───────────┘       └───────────┘
```

---

**Document Version**: 1.0
**Last Updated**: 2026-01-02
**Status**: Draft
**Owner**: Product Team
