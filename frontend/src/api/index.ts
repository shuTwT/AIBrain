import axios from 'axios'
import { useAuthStore } from '@/stores/auth'
import { toCamelKeys } from '@/lib/utils'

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
  (error) => Promise.reject(error),
)

api.interceptors.response.use(
  (response) => {
    if (response.data?.data && typeof response.data.data === 'object') {
      response.data.data = toCamelKeys(response.data.data)
    }
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      const authStore = useAuthStore()
      authStore.logout()
      window.location.href = '/login'
    }
    return Promise.reject(error)
  },
)

export default api

export const knowledgeBasesApi = {
  list: (page = 1, pageSize = 5) =>
    api.get('/knowledge-bases', { params: { page, page_size: pageSize } }),
  get: (id: string) => api.get(`/knowledge-bases/${id}`),
  create: (data: any) => api.post('/knowledge-bases', data),
  update: (id: string, data: any) => api.put(`/knowledge-bases/${id}`, data),
  delete: (id: string) => api.delete(`/knowledge-bases/${id}`),
}

export const documentsApi = {
  list: (kbId: string, page = 1, pageSize = 10, status?: string) =>
    api.get(`/knowledge-bases/${kbId}/documents`, {
      params: { page, page_size: pageSize, ...(status ? { status } : {}) },
    }),
  upload: (kbId: string, file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post(`/knowledge-bases/${kbId}/documents/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  delete: (docId: string) => api.delete(`/documents/${docId}`),
  reindex: (docId: string) => api.post(`/documents/${docId}/reindex`),
  download: (docId: string) => api.get(`/documents/${docId}/download`),
}

export const chatApi = {
  list: () => api.get('/chat/sessions'),
  get: (id: string) => api.get(`/chat/sessions/${id}`),
  create: (data: { knowledge_base_ids?: string[]; title?: string }) =>
    api.post('/chat/sessions', data),
  delete: (id: string) => api.delete(`/chat/sessions/${id}`),
}

export const dashboardApi = {
  getStats: () => api.get('/dashboard/stats'),
  getTrends: () => api.get('/dashboard/trends'),
}

import type { UserUpdateForm } from '@/types'

export const usersApi = {
  list: (page = 1, pageSize = 10, status?: string, search?: string) =>
    api.get('/users', {
      params: { page, page_size: pageSize, ...(status ? { status } : {}), ...(search ? { search } : {}) },
    }),
  get: (id: string) => api.get(`/users/${id}`),
  update: (id: string, data: UserUpdateForm) => api.patch(`/users/${id}`, data),
}

export const teamsApi = {
  list: (page = 1, pageSize = 20) =>
    api.get('/teams', { params: { page, page_size: pageSize } }),
  get: (id: string) => api.get(`/teams/${id}`),
  create: (data: { name: string; description?: string }) => api.post('/teams', data),
  update: (id: string, data: { name?: string; description?: string }) =>
    api.patch(`/teams/${id}`, data),
  delete: (id: string) => api.delete(`/teams/${id}`),
  listMembers: (teamId: string) => api.get(`/teams/${teamId}/members`),
  addMember: (teamId: string, userId: string, role = 'member') =>
    api.post(`/teams/${teamId}/members`, { user_id: userId, role }),
  removeMember: (teamId: string, userId: string) =>
    api.delete(`/teams/${teamId}/members/${userId}`),
}