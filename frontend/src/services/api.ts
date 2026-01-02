import axios, { AxiosInstance, AxiosError } from 'axios';

// API Configuration
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

// Create axios instance with base configuration
const apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for long-running queries
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add any auth tokens here if needed in future
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response;
  },
  (error: AxiosError) => {
    // Handle errors globally
    const errorMessage = error.response?.data || error.message || 'An unexpected error occurred';
    console.error('API Error:', errorMessage);
    return Promise.reject(error);
  }
);

// Type-safe API methods

// Connection API
export const connectionsAPI = {
  list: () => apiClient.get('/connections'),
  create: (data: any) => apiClient.post('/connections', data),
  get: (id: number) => apiClient.get(`/connections/${id}`),
  delete: (id: number) => apiClient.delete(`/connections/${id}`),
  test: (id: number) => apiClient.post(`/connections/${id}/test`),
};

// Metadata API
export const metadataAPI = {
  get: (connectionId: number) => apiClient.get(`/connections/${connectionId}/schema`),
  refresh: (connectionId: number) => apiClient.post(`/connections/${connectionId}/refresh`),
};

// Query API
export const queryAPI = {
  validate: (data: any) => apiClient.post('/query/validate', data),
  execute: (data: any) => apiClient.post('/query/execute', data),
  generate: (data: any) => apiClient.post('/query/generate', data),
};

// History API
export const historyAPI = {
  list: (params?: any) => apiClient.get('/query/history', { params }),
  get: (id: number) => apiClient.get(`/query/history/${id}`),
  delete: (id: number) => apiClient.delete(`/query/history/${id}`),
};

// Error handling utility
export const handleApiError = (error: any): string => {
  if (error.response) {
    // Server responded with error status
    const data = error.response.data;
    return data.detail || data.message || 'Server error occurred';
  } else if (error.request) {
    // Request made but no response
    return 'No response from server. Please check your connection.';
  } else {
    // Error in request setup
    return error.message || 'An unexpected error occurred';
  }
};

export default apiClient;
