export interface Column {
  name: string;
  data_type: string;
  is_nullable: boolean;
  default_value?: string;
}

export interface Table {
  name: string;
  schema: string;
  columns: Column[];
  row_count?: number;
}

export interface Schema {
  tables: Table[];
  views: Table[];
}

export interface MetadataResponse {
  connection_id: number;
  schema: Schema;
  extracted_at: string;
}
