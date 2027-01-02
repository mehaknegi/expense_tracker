const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const CLIENT_ID_KEY = 'expense-tracker-client-id'

export function getClientId() {
  let clientId = localStorage.getItem(CLIENT_ID_KEY)
  if (!clientId) {
    clientId = crypto.randomUUID()
    localStorage.setItem(CLIENT_ID_KEY, clientId)
  }
  return clientId
}

export function apiFetch(path, options = {}) {
  return fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      ...options.headers,
      'X-Client-ID': getClientId(),
    },
  })
}
