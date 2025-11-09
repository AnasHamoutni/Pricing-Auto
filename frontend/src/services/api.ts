import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1'

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Data Ingestion
export const uploadDataset = async (file: File, name: string, datasetType: string, description?: string) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('name', name)
  formData.append('dataset_type', datasetType)
  if (description) formData.append('description', description)

  const response = await api.post('/ingest/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

export const getDatasets = async () => {
  const response = await api.get('/ingest/datasets')
  return response.data
}

export const getDataset = async (id: number) => {
  const response = await api.get(`/ingest/datasets/${id}`)
  return response.data
}

export const previewDataset = async (id: number, limit = 100) => {
  const response = await api.get(`/ingest/datasets/${id}/preview?limit=${limit}`)
  return response.data
}

// Mapping
export const saveMapping = async (data: any) => {
  const response = await api.post('/mapping/save', data)
  return response.data
}

export const getMappings = async (datasetId?: number) => {
  const url = datasetId ? `/mapping/mappings?dataset_id=${datasetId}` : '/mapping/mappings'
  const response = await api.get(url)
  return response.data
}

export const applyMapping = async (mappingId: number) => {
  const response = await api.post(`/mapping/mappings/${mappingId}/apply`)
  return response.data
}

// Join
export const executeJoin = async (data: any) => {
  const response = await api.post('/join/execute', data)
  return response.data
}

// Modeling
export const runGLMModel = async (data: any) => {
  const response = await api.post('/model/run_glm', data)
  return response.data
}

export const getModelRuns = async () => {
  const response = await api.get('/model/runs')
  return response.data
}

export const getModelRun = async (id: number) => {
  const response = await api.get(`/model/runs/${id}`)
  return response.data
}

export const getModelStatus = async (id: number) => {
  const response = await api.get(`/model/runs/${id}/status`)
  return response.data
}

// Pricing
export const buildTariffTable = async (data: any) => {
  const response = await api.post('/pricing/build_tariff_table', data)
  return response.data
}

export const getTariffTables = async () => {
  const response = await api.get('/pricing/tariff_tables')
  return response.data
}

// Backtesting
export const runBacktest = async (data: any) => {
  const response = await api.post('/backtest/run', data)
  return response.data
}

export const getBacktestReports = async () => {
  const response = await api.get('/backtest/reports')
  return response.data
}

// Quotation
export const getQuote = async (data: any) => {
  const response = await api.post('/quote', data)
  return response.data
}
