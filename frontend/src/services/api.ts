import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Workflow APIs
export const workflowAPI = {
  create: async (workflow: any) => {
    const response = await api.post('/workflows/', workflow);
    return response.data;
  },
  list: async () => {
    const response = await api.get('/workflows/');
    return response.data;
  },
  get: async (id: number) => {
    const response = await api.get(`/workflows/${id}`);
    return response.data;
  },
  update: async (id: number, workflow: any) => {
    const response = await api.put(`/workflows/${id}`, workflow);
    return response.data;
  },
  delete: async (id: number) => {
    const response = await api.delete(`/workflows/${id}`);
    return response.data;
  },
  validate: async (id: number) => {
    const response = await api.post(`/workflows/${id}/validate`);
    return response.data;
  },
  execute: async (id: number, query: string, sessionId?: number) => {
    const response = await api.post(`/workflows/${id}/execute`, {
      query,
      session_id: sessionId,
    });
    return response.data;
  },
};

// Document APIs
export const documentAPI = {
  upload: async (file: File, chunkSize: number = 1000, overlap: number = 200, embeddingModel: string = 'openai') => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('chunk_size', chunkSize.toString());
    formData.append('overlap', overlap.toString());
    formData.append('embedding_model', embeddingModel);
    const response = await api.post('/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
  list: async () => {
    const response = await api.get('/documents/');
    return response.data;
  },
  get: async (id: number) => {
    const response = await api.get(`/documents/${id}`);
    return response.data;
  },
  delete: async (id: number) => {
    const response = await api.delete(`/documents/${id}`);
    return response.data;
  },
  search: async (query: string, topK: number = 5, embeddingModel: string = 'openai') => {
    const response = await api.post('/documents/search', {
      query,
      top_k: topK,
      embedding_model: embeddingModel,
    });
    return response.data;
  },
};

// Chat APIs
export const chatAPI = {
  createSession: async (workflowId: number, sessionName?: string) => {
    const response = await api.post('/chat/sessions', null, {
      params: {
        workflow_id: workflowId,
        session_name: sessionName,
      },
    });
    return response.data;
  },
  getMessages: async (sessionId: number) => {
    const response = await api.get(`/chat/sessions/${sessionId}/messages`);
    return response.data;
  },
  getSession: async (sessionId: number) => {
    const response = await api.get(`/chat/sessions/${sessionId}`);
    return response.data;
  },
};

export default api;

