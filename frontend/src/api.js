import axios from 'axios'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  timeout: 30000,
})

export const request = async (method, path, data, config = {}) =>
  (await api.request({ method, url: path, data, ...config })).data
export const get = path => request('get', path)

export function errorText(error) {
  if (!error.response) {
    return error.code === 'ECONNABORTED'
      ? 'The workspace took too long to respond. Please try again.'
      : 'Unable to connect to the workspace. Check your connection and try again.'
  }
  const detail = error.response.data?.detail
  return Array.isArray(detail)
    ? detail.map(x => x.loc.join('.') + ': ' + x.msg).join('; ')
    : detail || error.message || 'Request failed'
}

