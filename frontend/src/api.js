import axios from 'axios'

// Change baseURL if your backend runs elsewhere
export const api = axios.create({
  baseURL: 'http://127.0.0.1:8000',
})

export function setAuth(token) {
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
  } else {
    delete api.defaults.headers.common['Authorization']
  }
}