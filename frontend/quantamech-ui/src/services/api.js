import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'

const API = axios.create({
  baseURL: `${API_URL}/api/v1`,
  headers: { 'X-API-Key': 'quantamech-dev-key-123' }
})

export const analyzeCAD = async (file, params) => {
  const form = new FormData()
  form.append('file',           file)
  form.append('applied_load',   params.load       || 1000)
  form.append('temperature',    params.temperature || 25)
  form.append('component_name', params.name        || 'Component')
  return API.post('/pipeline/analyze', form)
}

export const downloadPDF = async (file, params) => {
  const form = new FormData()
  if (file) form.append('file', file)
  form.append('applied_load',   params.load       || 1000)
  form.append('temperature',    params.temperature || 25)
  form.append('component_name', params.name        || 'Component')
  return API.post('/pipeline/analyze/download-pdf', form, {
    responseType: 'blob'
  })
}

export const getHistory     = () => API.get('/pipeline/history')
export const trainSurrogate = () => API.post('/surrogate/train')
export const trainFMEA      = () => API.post('/fmea/train')
export const getStatus      = () => API.get('/pipeline/status')