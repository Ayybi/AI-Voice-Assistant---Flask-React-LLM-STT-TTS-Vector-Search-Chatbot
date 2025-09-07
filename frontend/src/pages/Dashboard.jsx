import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { ArrowLeft, Settings, Activity, Mic, Volume2, Brain, Database } from 'lucide-react'
import ChatWindow from '../components/ChatWindow'
import { api } from '../api/apiClient'

const Dashboard = () => {
  const [activeTab, setActiveTab] = useState('chat')
  const [serviceStatus, setServiceStatus] = useState({})
  const [isLoadingStatus, setIsLoadingStatus] = useState(true)

  useEffect(() => {
    loadServiceStatus()
  }, [])

  const loadServiceStatus = async () => {
    try {
      setIsLoadingStatus(true)
      const response = await api.getStatus()
      const statusMap = {}
      response.data.services.forEach(service => {
        statusMap[service.service] = service
      })
      setServiceStatus(statusMap)
    } catch (err) {
      console.error('Error loading service status:', err)
    } finally {
      setIsLoadingStatus(false)
    }
  }

  const getStatusColor = (available) => {
    return available ? 'text-green-600' : 'text-red-600'
  }

  const getStatusIcon = (available) => {
    return available ? '🟢' : '🔴'
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-4">
            <div className="flex items-center space-x-4">
              <Link
                to="/"
                className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <ArrowLeft className="w-5 h-5 text-gray-600" />
              </Link>
              <h1 className="text-2xl font-bold text-gray-900">AI Assistant Dashboard</h1>
            </div>
            <button
              onClick={() => setActiveTab(activeTab === 'settings' ? 'chat' : 'settings')}
              className="btn-secondary flex items-center space-x-2"
            >
              <Settings className="w-4 h-4" />
              <span>Settings</span>
            </button>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'chat' ? (
          <div className="bg-white rounded-lg shadow-lg h-[calc(100vh-200px)]">
            <ChatWindow />
          </div>
        ) : (
          <div className="space-y-6">
            {/* Service Status */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold">Service Status</h2>
                <button
                  onClick={loadServiceStatus}
                  disabled={isLoadingStatus}
                  className="btn-secondary text-sm"
                >
                  <Activity className="w-4 h-4 mr-2" />
                  Refresh
                </button>
              </div>

              {isLoadingStatus ? (
                <div className="flex justify-center py-8">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
                </div>
              ) : (
                <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
                  {Object.entries(serviceStatus).map(([service, status]) => (
                    <div key={service} className="border rounded-lg p-4">
                      <div className="flex items-center justify-between mb-2">
                        <h3 className="font-medium capitalize">{service}</h3>
                        <span className="text-lg">
                          {getStatusIcon(status.available)}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mb-1">
                        Provider: {status.provider}
                      </p>
                      <p className={`text-sm ${getStatusColor(status.available)}`}>
                        {status.available ? 'Available' : 'Unavailable'}
                      </p>
                      {status.message && (
                        <p className="text-xs text-gray-500 mt-1">
                          {status.message}
                        </p>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>

            {/* Service Configuration */}
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">Service Configuration</h2>
              <div className="space-y-4">
                <div className="grid md:grid-cols-2 gap-4">
                  <div className="border rounded-lg p-4">
                    <div className="flex items-center space-x-2 mb-2">
                      <Brain className="w-5 h-5 text-primary-600" />
                      <h3 className="font-medium">LLM Service</h3>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">
                      Current: {serviceStatus.llm?.provider || 'Unknown'}
                    </p>
                    <div className="space-y-2">
                      <button className="btn-secondary text-sm w-full">Switch to Gemini</button>
                      <button className="btn-secondary text-sm w-full">Switch to Ollama</button>
                    </div>
                  </div>

                  <div className="border rounded-lg p-4">
                    <div className="flex items-center space-x-2 mb-2">
                      <Mic className="w-5 h-5 text-primary-600" />
                      <h3 className="font-medium">STT Service</h3>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">
                      Current: {serviceStatus.stt?.provider || 'Unknown'}
                    </p>
                    <div className="space-y-2">
                      <button className="btn-secondary text-sm w-full">Switch to Vosk</button>
                      <button className="btn-secondary text-sm w-full">Switch to Coqui</button>
                    </div>
                  </div>

                  <div className="border rounded-lg p-4">
                    <div className="flex items-center space-x-2 mb-2">
                      <Volume2 className="w-5 h-5 text-primary-600" />
                      <h3 className="font-medium">TTS Service</h3>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">
                      Current: {serviceStatus.tts?.provider || 'Unknown'}
                    </p>
                    <div className="space-y-2">
                      <button className="btn-secondary text-sm w-full">Switch to Coqui TTS</button>
                      <button className="btn-secondary text-sm w-full">Switch to pyttsx3</button>
                    </div>
                  </div>

                  <div className="border rounded-lg p-4">
                    <div className="flex items-center space-x-2 mb-2">
                      <Database className="w-5 h-5 text-primary-600" />
                      <h3 className="font-medium">Vector DB</h3>
                    </div>
                    <p className="text-sm text-gray-600 mb-2">
                      Current: {serviceStatus.vector_db?.provider || 'Unknown'}
                    </p>
                    <div className="space-y-2">
                      <button className="btn-secondary text-sm w-full">Switch to ChromaDB</button>
                      <button className="btn-secondary text-sm w-full">Switch to FAISS</button>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* API Documentation */}
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">API Endpoints</h2>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between items-center py-2 border-b">
                  <span className="font-mono">POST /api/v1/chat</span>
                  <span className="text-gray-600">Conversational AI</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b">
                  <span className="font-mono">POST /api/v1/speech-to-text</span>
                  <span className="text-gray-600">Audio transcription</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b">
                  <span className="font-mono">POST /api/v1/text-to-speech</span>
                  <span className="text-gray-600">Audio synthesis</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b">
                  <span className="font-mono">POST /api/v1/embed</span>
                  <span className="text-gray-600">Text embeddings</span>
                </div>
                <div className="flex justify-between items-center py-2 border-b">
                  <span className="font-mono">POST /api/v1/vector-search</span>
                  <span className="text-gray-600">Semantic search</span>
                </div>
                <div className="flex justify-between items-center py-2">
                  <span className="font-mono">GET /api/v1/status</span>
                  <span className="text-gray-600">Service status</span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default Dashboard
