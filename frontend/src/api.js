import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
})

export async function searchLegal(query, docType = null) {
  const body = { query }
  if (docType) body.doc_type = docType
  const resp = await api.post('/search', body)
  return resp.data
}

export async function getLawDetail(lawId) {
  const resp = await api.get(`/law/${lawId}`)
  return resp.data
}
