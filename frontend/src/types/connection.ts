export interface Connection {
  id: number;
  name: string;
  db_type: string;
  created_at: string;
  updated_at: string;
}

export interface ConnectionFormData {
  name: string;
  host: string;
  port: number;
  database: string;
  username: string;
  password: string;
  db_type: string;
}

export interface ConnectionTestResult {
  success: boolean;
  message: string;
  latency_ms?: number;
}
