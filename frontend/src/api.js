import axios from 'axios'
export const api = axios.create({baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000', timeout: 30000})
api.interceptors.request.use(config => {
  if (!config.url.startsWith('/api/statements/')) {
    const key = sessionStorage.getItem('cd-admin')
    if (key) config.headers['X-Admin-Key'] = key
  }
  return config
})
export const request = async (method, path, data, config={}) => (await api.request({method,url:path,data,...config})).data
export const get = path => request('get',path)
export function errorText(error) {
  const detail = error.response?.data?.detail
  return Array.isArray(detail) ? detail.map(x => x.loc.join('.') + ': ' + x.msg).join('; ') : detail || error.message || 'Request failed'
}
