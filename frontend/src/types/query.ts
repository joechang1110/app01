export interface QueryRequest {
  connection_id: number;
  sql: string;
  add_limit?: boolean;
}

export interface QueryResult {
  columns: string[];
  rows: any[][];
  row_count: number;
  execution_time_ms: number;
}

export interface QueryError {
  detail: string;
  error_type?: string;
}

export interface ValidationRequest {
  sql: string;
}

export interface ValidationResponse {
  is_valid: boolean;
  errors: string[];
  warnings: string[];
  modified_sql?: string;
}

export interface NLQueryRequest {
  connection_id: number;
  natural_language: string;
  use_schema?: boolean;
}

export interface NLQueryResponse {
  sql: string;
  explanation: string;
  confidence?: string;
}
