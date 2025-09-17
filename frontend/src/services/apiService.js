import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth token if needed
api.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor for handling errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    console.error('API Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export const apiService = {
  // Workflow endpoints
  getWorkflows: () => api.get('/api/workflows/').then(res => res.data),
  getWorkflow: (id) => api.get(`/api/workflows/${id}`).then(res => res.data),
  createWorkflow: (workflow) => api.post('/api/workflows/', workflow).then(res => res.data),
  updateWorkflow: (id, workflow) => api.put(`/api/workflows/${id}`, workflow).then(res => res.data),
  deleteWorkflow: (id) => api.delete(`/api/workflows/${id}`).then(res => res.data),

  // Component endpoints
  getWorkflowComponents: (workflowId) => api.get(`/api/workflows/${workflowId}/components/`).then(res => res.data),
  createComponent: (workflowId, component) => api.post(`/api/workflows/${workflowId}/components/`, component).then(res => res.data),
  updateComponent: (id, component) => api.put(`/api/components/${id}`, component).then(res => res.data),
  deleteComponent: (id) => api.delete(`/api/components/${id}`).then(res => res.data),

  // Connection endpoints
  getWorkflowConnections: (workflowId) => api.get(`/api/workflows/${workflowId}/connections/`).then(res => res.data),
  createConnection: (workflowId, connection) => api.post(`/api/workflows/${workflowId}/connections/`, connection).then(res => res.data),
  deleteConnection: (id) => api.delete(`/api/connections/${id}`).then(res => res.data),

  // Document endpoints
  uploadDocument: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    return api.post('/api/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }).then(res => res.data);
  },
  getDocuments: () => api.get('/api/documents/').then(res => res.data),
  deleteDocument: (id) => api.delete(`/api/documents/${id}`).then(res => res.data),

  // Chat endpoints
  executeWorkflow: (workflowId, message) => api.post(`/api/workflows/${workflowId}/execute`, message).then(res => res.data),
  getChatHistory: (workflowId) => api.get(`/api/workflows/${workflowId}/chat/`).then(res => res.data),
  sendMessage: (message) => api.post('/api/chat/', message).then(res => res.data),

  // Health check
  healthCheck: () => api.get('/health').then(res => res.data),
};

export default apiService;
