import { useState, useEffect, useCallback } from 'react';
import { connectionsAPI, handleApiError } from '../services/api';
import { Connection, ConnectionFormData, ConnectionTestResult } from '../types/connection';
import { message } from 'antd';

export const useConnections = () => {
  const [connections, setConnections] = useState<Connection[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchConnections = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await connectionsAPI.list();
      setConnections(response.data.connections || []);
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error(errorMessage);
    } finally {
      setLoading(false);
    }
  }, []);

  const addConnection = async (data: ConnectionFormData): Promise<boolean> => {
    setLoading(true);
    setError(null);
    try {
      await connectionsAPI.create(data);
      message.success('Connection added successfully');
      await fetchConnections();
      return true;
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error('Failed to add connection: ' + errorMessage);
      return false;
    } finally {
      setLoading(false);
    }
  };

  const deleteConnection = async (id: number): Promise<boolean> => {
    setLoading(true);
    setError(null);
    try {
      await connectionsAPI.delete(id);
      message.success('Connection deleted successfully');
      await fetchConnections();
      return true;
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error('Failed to delete connection: ' + errorMessage);
      return false;
    } finally {
      setLoading(false);
    }
  };

  const testConnection = async (id: number): Promise<ConnectionTestResult | null> => {
    try {
      const response = await connectionsAPI.test(id);
      const result = response.data;
      if (result.success) {
        message.success(`Connection successful! Latency: ${result.latency_ms}ms`);
      } else {
        message.error(`Connection failed: ${result.message}`);
      }
      return result;
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      message.error('Failed to test connection: ' + errorMessage);
      return null;
    }
  };

  useEffect(() => {
    fetchConnections();
  }, [fetchConnections]);

  return {
    connections,
    loading,
    error,
    fetchConnections,
    addConnection,
    deleteConnection,
    testConnection,
  };
};
