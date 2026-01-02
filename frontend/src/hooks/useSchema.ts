import { useState, useEffect, useCallback } from 'react';
import { metadataAPI, handleApiError } from '../services/api';
import { MetadataResponse } from '../types/schema';
import { message } from 'antd';

export const useSchema = (connectionId: number | null) => {
  const [metadata, setMetadata] = useState<MetadataResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchSchema = useCallback(async () => {
    if (!connectionId) {
      setMetadata(null);
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const response = await metadataAPI.get(connectionId);
      setMetadata(response.data);
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error('Failed to fetch schema: ' + errorMessage);
    } finally {
      setLoading(false);
    }
  }, [connectionId]);

  const refreshSchema = async () => {
    if (!connectionId) return;

    setLoading(true);
    setError(null);
    try {
      message.loading({ content: 'Refreshing schema...', key: 'refresh' });
      const response = await metadataAPI.refresh(connectionId);
      setMetadata(response.data);
      message.success({ content: 'Schema refreshed successfully', key: 'refresh' });
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error({ content: 'Failed to refresh schema: ' + errorMessage, key: 'refresh' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSchema();
  }, [fetchSchema]);

  return {
    metadata,
    loading,
    error,
    refreshSchema,
  };
};
