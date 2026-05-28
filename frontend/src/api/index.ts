import axios from 'axios'
import { useAuthStore } from '@/stores/auth'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore()
      authStore.logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default api

export const knowledgeBasesApi = {
  list: () => api.get('/knowledge-bases'),
  get: (id: string) => api.get(`/knowledge-bases/${id}`),
  create: (data: any) => api.post('/knowledge-bases', data),
  update: (id: string, data: any) => api.put(`/knowledge-bases/${id}`, data),
  delete: (id: string) => api.delete(`/knowledge-bases/${id}`),
}

export const documentsApi = {
  list: (kbId: string) => api.get(`/knowledge-bases/${kbId}/documents`),
  upload: (kbId: string, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/knowledge-bases/${kbId}/documents/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  delete: (kbId: string, docId: string) =>
    api.delete(`/knowledge-bases/${kbId}/documents/${docId}`),
}

export const chatApi = {
  list: () => api.get('/chat/sessions'),
  get: (id: string) => api.get(`/chat/sessions/${id}`),
  create: (data: any) => api.post('/chat/sessions', data),
  delete: (id: string) => api.delete(`/chat/sessions/${id}`),
}

export const dashboardApi = {
  getStats: () => api.get('/dashboard/stats'),
  getTrend: () => api.get('/dashboard/trend'),
}

export const usersApi = {
  list: () => api.get('/users'),
  get: (id: string) => api.get(`/users/${id}`),
  update: (id: string, data: any) => api.put(`/users/${id}`, data),
  delete: (id: string) => api.delete(`/users/${id}`),
}

export const teamsApi = {
  list: () => api.get('/teams'),
  get: (id: string) => api.get(`/teams/${id}`),
  create: (data: any) => api.post('/teams', data),
  update: (id: string, data: any) => api.put(`/teams/${id}`, data),
  delete: (id: string) => api.delete(`/teams/${id}`),
}