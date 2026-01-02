import { useState, useEffect, useCallback } from 'react';
import { historyAPI, handleApiError } from '../services/api';
import { HistoryItem, HistoryListResponse, HistoryFilters } from '../types/history';
import { message } from 'antd';

export const useHistory = (initialFilters?: HistoryFilters) => {
  const [history, setHistory] = useState<HistoryItem[]>([]);
  const [total, setTotal] = useState(0);
  const [totalPages, setTotalPages] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<HistoryFilters>(
    initialFilters || { page: 1, page_size: 20 }
  );

  const fetchHistory = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await historyAPI.list(filters);
      const data: HistoryListResponse = response.data;
      setHistory(data.items);
      setTotal(data.total);
      setTotalPages(data.total_pages);
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      setError(errorMessage);
      message.error('Failed to fetch history: ' + errorMessage);
    } finally {
      setLoading(false);
    }
  }, [filters]);

  const deleteHistoryItem = async (id: number): Promise<boolean> => {
    try {
      await historyAPI.delete(id);
      message.success('History item deleted successfully');
      await fetchHistory();
      return true;
    } catch (err: any) {
      const errorMessage = handleApiError(err);
      message.error('Failed to delete history item: ' + errorMessage);
      return false;
    }
  };

  const updateFilters = (newFilters: Partial<HistoryFilters>) => {
    setFilters((prev) => ({ ...prev, ...newFilters }));
  };

  useEffect(() => {
    fetchHistory();
  }, [fetchHistory]);

  return {
    history,
    total,
    totalPages,
    loading,
    error,
    filters,
    updateFilters,
    fetchHistory,
    deleteHistoryItem,
  };
};
