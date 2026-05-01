import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 300000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.detail || error.message || '请求失败'
    ElMessage.error(message)
    return Promise.reject(error)
  }
)

export const paperApi = {
  upload: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/papers/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
  },

  getAll: (params = {}) => api.get('/papers/', { params }),

  getById: (id) => api.get(`/papers/${id}`),

  update: (id, data) => api.put(`/papers/${id}`, data),

  delete: (id) => api.delete(`/papers/${id}`),

  download: (id) => api.get(`/papers/${id}/download`, {
    responseType: 'blob'
  }),

  search: (keyword, params = {}) => api.get('/papers/search/', {
    params: { keyword, ...params }
  }),

  summarize: (id, summaryType = 'standard') => api.post(`/papers/${id}/summarize`, null, {
    params: { summary_type: summaryType }
  }),

  getSummary: (id, summaryType) => api.get(`/papers/${id}/summary`, {
    params: summaryType ? { summary_type: summaryType } : {}
  }),

  analyze: (id, analysisType = 'deep') => api.post(`/papers/${id}/analyze`, null, {
    params: { analysis_type: analysisType }
  }),

  getAnalysis: (id, analysisType) => api.get(`/papers/${id}/analysis`, {
    params: analysisType ? { analysis_type: analysisType } : {}
  }),

  ask: (id, question) => api.post(`/papers/${id}/ask`, null, {
    params: { question }
  })
}

export const comparisonApi = {
  compare: (paperIds, comparisonType = 'comprehensive') => api.post('/comparison/compare', {
    paper_ids: paperIds,
    comparison_type: comparisonType
  }),

  literatureReview: (paperIds) => api.post('/comparison/literature-review', {
    paper_ids: paperIds
  }),

  getAll: (params = {}) => api.get('/comparison/', { params }),

  getById: (id) => api.get(`/comparison/${id}`),

  delete: (id) => api.delete(`/comparison/${id}`),

  getByPaper: (paperId, params = {}) => api.get(`/comparison/paper/${paperId}`, { params })
}

export const analysisApi = {
  getStatus: () => api.get('/analysis/status')
}

export const settingsApi = {
  getProviders: (includeInactive = false) => api.get('/settings/providers', {
    params: { include_inactive: includeInactive }
  }),

  getProvider: (id) => api.get(`/settings/providers/${id}`),

  getDefaultProvider: () => api.get('/settings/providers/default'),

  createProvider: (data) => api.post('/settings/providers', data),

  updateProvider: (id, data) => api.put(`/settings/providers/${id}`, data),

  deleteProvider: (id) => api.delete(`/settings/providers/${id}`),

  setDefaultProvider: (id) => api.put(`/settings/providers/${id}/set-default`),

  testProvider: (baseUrl, apiKey, model) => api.post('/settings/providers/test', {
    base_url: baseUrl,
    api_key: apiKey,
    model: model
  }),

  testExistingProvider: (id, testMessage) => api.post(`/settings/providers/${id}/test`, {
    test_message: testMessage
  })
}

export default api
