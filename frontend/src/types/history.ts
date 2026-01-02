export interface HistoryItem {
  id: number;
  connection_id: number;
  query_text: string;
  query_type: 'manual' | 'generated';
  execution_time_ms: number;
  row_count: number;
  success: boolean;
  error_message?: string;
  executed_at: string;
}

export interface HistoryFilters {
  connection_id?: number;
  success?: boolean;
  query_type?: 'manual' | 'generated';
  start_date?: string;
  end_date?: string;
  page?: number;
  page_size?: number;
}

export interface HistoryListResponse {
  items: HistoryItem[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}
