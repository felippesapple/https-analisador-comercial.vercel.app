import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export const goalsAPI = {
  getAll: () => api.get('/api/goals'),
  getById: (id) => api.get(`/api/goals/${id}`),
  create: (data) => api.post('/api/goals', data),
  update: (id, data) => api.put(`/api/goals/${id}`, data),
  delete: (id) => api.delete(`/api/goals/${id}`),
}

export const allocationsAPI = {
  create: (data) => api.post('/api/allocations', data),
  getByGoal: (goalId) => api.get(`/api/allocations/goal/${goalId}`),
  getByEntity: (entityId) => api.get(`/api/allocations/entity/${entityId}`),
  delete: (id) => api.delete(`/api/allocations/${id}`),
}

export const analyticsAPI = {
  performance: (data) => api.post('/api/analytics/performance', data),
  timeseries: (data) => api.post('/api/analytics/timeseries', data),
  distribution: (data) => api.post('/api/analytics/distribution', data),
  outliers: (data) => api.post('/api/analytics/outliers', data),
  correlation: (data) => api.post('/api/analytics/correlation', data),
  forecast: (data) => api.post('/api/analytics/forecast', data),
}

export const excelAPI = {
  importEntities: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/api/excel/import/entities', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },
  exportAllocations: (goalId) => {
    return api.get(`/api/excel/export/allocations/${goalId}`, {
      responseType: 'blob',
    })
  },
  downloadTemplate: (templateType) => {
    return api.get(`/api/excel/template/${templateType}`, {
      responseType: 'blob',
    })
  },
}

export default api
