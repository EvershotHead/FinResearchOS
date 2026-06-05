import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || ''

const api = axios.create({
  baseURL: API_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Health API
export const healthApi = {
  check: () => api.get('/api/health'),
  ready: () => api.get('/api/health/ready'),
}

// Data Sources API
export const dataApi = {
  listSources: () => api.get('/api/data/sources'),
  searchSymbols: (query: string, source?: string) =>
    api.get('/api/data/search', { params: { query, source } }),
  getOHLCV: (symbol: string, startDate: string, endDate: string, source: string = 'csv') =>
    api.get(`/api/data/ohlcv/${symbol}`, { params: { start_date: startDate, end_date: endDate, source } }),
  uploadCSV: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/api/data/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  getDataQuality: (symbol: string) => api.get(`/api/data/quality/${symbol}`),
  listSamples: () => api.get('/api/data/samples'),
}

// Analysis API
export const analysisApi = {
  analyzeAsset: (params: {
    symbol: string
    start_date: string
    end_date: string
    source?: string
    risk_free_rate?: number
  }) => api.post('/api/analysis/asset', null, { params }),
  generateReport: (params: {
    symbol: string
    start_date: string
    end_date: string
    source?: string
    format?: string
    risk_free_rate?: number
  }) => api.post('/api/analysis/report', null, { params }),
  getMetrics: () => api.get('/api/analysis/metrics'),
}

export default api
