import { useState } from 'react';
import { queryAPI, handleApiError } from '../services/api';
import {
  QueryRequest,
  QueryResult,
  ValidationResponse,
  NLQueryRequest,
  NLQueryResponse,
} from '../types/query';
import { message } from 'antd';

export const useQuery = () => {
  const [result, setResult] = useState<QueryResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const executeQuery = async (request: QueryRequest): Promise<boolean> => {
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const response = await queryAPI.execute(request);
      setResult(response.data);
      message.success(
        `Query executed successfully! ${response.data.row_count} rows returned in ${response.data.execution_time_ms}ms`
      );
      return true;
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error('Query execution failed: ' + errorMessage);
      return false;
    } finally {
      setLoading(false);
    }
  };

  const validateQuery = async (sql: string): Promise<ValidationResponse | null> => {
    try {
      const response = await queryAPI.validate({ sql });
      return response.data;
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      message.error('Validation failed: ' + errorMessage);
      return null;
    }
  };

  const generateSQL = async (
    request: NLQueryRequest
  ): Promise<NLQueryResponse | null> => {
    setLoading(true);
    setError(null);
    try {
      const response = await queryAPI.generate(request);
      message.success('SQL generated successfully!');
      return response.data;
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error('Failed to generate SQL: ' + errorMessage);
      return null;
    } finally {
      setLoading(false);
    }
  };

  const clearResults = () => {
    setResult(null);
    setError(null);
  };

  return {
    result,
    loading,
    error,
    executeQuery,
    validateQuery,
    generateSQL,
    clearResults,
  };
};
