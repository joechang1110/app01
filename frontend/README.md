# Database Query Tool - Frontend

React + TypeScript frontend for the Database Query Tool with Natural Language Support.

## Tech Stack

- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **UI Framework**: Ant Design v5
- **Routing**: React Router v6
- **State Management**: React Hooks
- **Admin Framework**: Refine v4
- **Code Editor**: Monaco Editor
- **HTTP Client**: Axios

## Features

- Database connection management with testing capability
- Interactive schema explorer with search and tree view
- SQL query editor with syntax highlighting (Monaco Editor)
- Natural language to SQL conversion powered by OpenAI
- Query validation and execution
- Query results visualization in interactive tables
- Query history with filtering and re-run capability
- Responsive design for desktop and tablet

## Project Structure

```
frontend/src/
├── components/
│   ├── connections/          # Connection management components
│   │   ├── ConnectionForm.tsx
│   │   ├── ConnectionCard.tsx
│   │   └── ConnectionList.tsx
│   ├── schema/              # Schema explorer components
│   │   ├── TableTree.tsx
│   │   ├── ColumnDetails.tsx
│   │   └── SchemaExplorer.tsx
│   ├── query/               # Query editor components
│   │   ├── SQLEditor.tsx
│   │   ├── NLQueryInput.tsx
│   │   ├── QueryControls.tsx
│   │   └── ResultsTable.tsx
│   ├── history/             # Query history components
│   │   ├── QueryHistoryItem.tsx
│   │   └── QueryHistoryList.tsx
│   ├── layout/              # Layout components
│   │   ├── Header.tsx
│   │   ├── Sidebar.tsx
│   │   └── Layout.tsx
│   └── ErrorBoundary.tsx    # Global error boundary
├── hooks/                   # Custom React hooks
│   ├── useConnections.ts
│   ├── useSchema.ts
│   ├── useQuery.ts
│   └── useHistory.ts
├── pages/                   # Page components
│   ├── Dashboard.tsx
│   ├── Connections.tsx
│   ├── QueryEditor.tsx
│   └── History.tsx
├── services/                # API services
│   └── api.ts
├── types/                   # TypeScript type definitions
│   ├── connection.ts
│   ├── schema.ts
│   ├── query.ts
│   └── history.ts
├── App.tsx                  # Main app component
└── main.tsx                 # App entry point
```

## Setup Instructions

### Prerequisites

- Node.js 18+ and npm
- Backend server running on port 8000

### Installation

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Configure environment variables:
```bash
# .env file
VITE_API_BASE_URL=http://localhost:8000/api
```

3. Start development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

## Available Scripts

- `npm run dev` - Start development server with hot reload
- `npm run build` - Build for production
- `npm run preview` - Preview production build locally
- `npm run lint` - Run ESLint for code quality

## Key Features Explained

### 1. Connection Management
- Add PostgreSQL database connections
- Test connection health with latency measurement
- Delete connections with confirmation
- Encrypted connection strings (handled by backend)

### 2. Schema Explorer
- Hierarchical tree view of tables and views
- Column details with data types and constraints
- Search/filter functionality
- Click to copy column names
- Refresh schema metadata

### 3. Query Editor
- Monaco Editor with SQL syntax highlighting
- Keyboard shortcut: Ctrl+Enter to execute
- Auto-complete support
- Theme: VS Dark

### 4. Natural Language Queries
- Convert plain English to SQL using AI
- Schema-aware query generation
- Explanation of generated queries
- Confidence scoring

### 5. Query Execution
- Automatic query validation (SELECT-only)
- Auto-add LIMIT clause (configurable)
- 30-second timeout protection
- Results displayed in interactive table with pagination
- Execution time and row count metrics

### 6. Query History
- Automatic history tracking
- Filter by connection, status, and type
- Re-run historical queries
- Pagination support
- Delete history items

## API Integration

The frontend communicates with the backend REST API:

```typescript
// Base URL
const API_BASE_URL = 'http://localhost:8000/api';

// Endpoints
- POST /connections          - Create connection
- GET /connections           - List connections
- DELETE /connections/{id}   - Delete connection
- POST /connections/{id}/test - Test connection
- GET /connections/{id}/schema - Get schema
- POST /connections/{id}/refresh - Refresh schema
- POST /query/validate       - Validate SQL
- POST /query/execute        - Execute query
- POST /query/generate       - Generate SQL from NL
- GET /query/history         - Get query history
- DELETE /query/history/{id} - Delete history item
```

## Error Handling

- Global error boundary catches React errors
- API errors displayed with user-friendly messages
- Form validation with inline error messages
- Loading states for all async operations
- Confirmation dialogs for destructive actions

## Keyboard Shortcuts

- `Ctrl+Enter` - Execute query in SQL editor

## Responsive Design

- Mobile-friendly layout
- Tablet optimization
- Desktop full-feature experience
- Collapsible sidebar on smaller screens

## Performance Optimizations

- Component lazy loading (if needed)
- Efficient re-rendering with React.memo
- Debounced search inputs
- Pagination for large datasets
- Virtual scrolling for large result sets

## Browser Support

- Chrome (latest)
- Firefox (latest)
- Safari (latest)
- Edge (latest)

## Troubleshooting

### Port already in use
```bash
# Change port in vite.config.ts
export default defineConfig({
  server: {
    port: 5174
  }
})
```

### Backend connection errors
- Ensure backend is running on port 8000
- Check CORS configuration in backend
- Verify API_BASE_URL in .env

### Monaco Editor not loading
- Clear node_modules and reinstall
- Check browser console for errors
- Ensure @monaco-editor/react is installed

## Development Tips

1. **Hot Module Replacement**: Vite provides fast HMR for instant updates
2. **TypeScript**: Leverage type safety - define types in `/types` directory
3. **Hooks**: Extract reusable logic into custom hooks
4. **Components**: Keep components small and focused
5. **Error Handling**: Always handle loading and error states

## Production Build

```bash
# Build optimized production bundle
npm run build

# Output: dist/ directory
# Serve with any static file server
npm run preview
```

## Future Enhancements

- Dark/light theme toggle
- Export query results to CSV/Excel
- Saved queries/favorites
- Query formatting (SQL beautifier)
- Multi-tab query editor
- Chart visualizations for query results
- Real-time collaboration features

## License

Internal use only
