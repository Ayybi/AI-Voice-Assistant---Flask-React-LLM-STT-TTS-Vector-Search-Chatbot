import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
apiClient.interceptors.request.use(
  (config) => {
    // Add auth token if available
    const token = localStorage.getItem('auth_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response?.status === 401) {
      // Handle unauthorized access
      localStorage.removeItem('auth_token')
      window.location.href = '/'
    }
    return Promise.reject(error)
  }
)

// API methods
export const api = {
  // Health check
  health: () => apiClient.get('/health'),
  
  // Chat
  chat: (message, context = null, conversationId = null) =>
    apiClient.post('/chat', {
      message,
      context,
      conversation_id: conversationId,
    }),
  
  // Speech to text
  speechToText: (audioFile) => {
    const formData = new FormData()
    formData.append('audio', audioFile)
    return apiClient.post('/speech-to-text', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    })
  },
  
  // Text to speech
  textToSpeech: (text) =>
    apiClient.post('/text-to-speech', { text }, {
      responseType: 'blob',
    }),
  
  // Embeddings
  embedText: (text) =>
    apiClient.post('/embed', { text }),
  
  embedTexts: (texts) =>
    apiClient.post('/embed/batch', { texts }),
  
  // Vector search
  vectorSearch: (query, k = 5, collectionName = null) =>
    apiClient.post('/vector-search', {
      query,
      k,
      collection_name: collectionName,
    }),
  
  // Documents
  addDocuments: (texts, metadatas = null, collectionName = null) =>
    apiClient.post('/documents', {
      texts,
      metadatas,
      collection_name: collectionName,
    }),
  
  // Provider management
  switchProvider: (service, provider, config = null) =>
    apiClient.post('/provider/switch', {
      service,
      provider,
      config,
    }),
  
  // Status
  getStatus: () => apiClient.get('/status'),
}

export default apiClient
