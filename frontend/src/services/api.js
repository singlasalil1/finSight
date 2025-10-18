import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Upload API
export const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);

  return api.post('/uploads/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });
};

export const getUploads = () => api.get('/uploads/');
export const deleteUpload = (uploadId) => api.delete(`/uploads/${uploadId}`);

// Transactions API
export const getTransactions = (params = {}) => api.get('/transactions/', { params });
export const getTransaction = (id) => api.get(`/transactions/${id}`);
export const getPersonTransactions = (personName) =>
  api.get(`/transactions/person/${encodeURIComponent(personName)}`);
export const updateTransactionCategory = (id, categoryId) =>
  api.patch(`/transactions/${id}/category`, null, { params: { category_id: categoryId } });
export const getTransactionStats = () => api.get('/transactions/stats/summary');

// Analytics API
export const getDashboard = () => api.get('/analytics/dashboard');
export const getYearlySummary = (year) => api.get(`/analytics/yearly/${year}`);
export const getMonthlySummary = (year, month) => api.get(`/analytics/monthly/${year}/${month}`);
export const getAvailableYears = () => api.get('/analytics/years');
export const getCategorySummary = (year = null) =>
  api.get('/analytics/categories', { params: year ? { year } : {} });
export const getPeopleSummary = () => api.get('/analytics/people');
export const getPersonDetail = (personName) =>
  api.get(`/analytics/people/${encodeURIComponent(personName)}`);

// Categories API
export const getCategories = () => api.get('/categories/');
export const createCategory = (data) => api.post('/categories/', data);
export const updateCategory = (id, data) => api.patch(`/categories/${id}`, data);
export const deleteCategory = (id) => api.delete(`/categories/${id}`);

export default api;
