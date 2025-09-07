import React from 'react'
import { Link } from 'react-router-dom'
import { Mic, MessageSquare, Brain, Database } from 'lucide-react'

const Home = () => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100">
      <div className="container mx-auto px-4 py-16">
        {/* Header */}
        <div className="text-center mb-16">
          <h1 className="text-5xl font-bold text-gray-900 mb-4">
            AI Voice & Video Assistant
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            A powerful AI assistant with swappable LLM, STT, TTS, and Vector DB providers.
            Built with Flask, React, and modern AI technologies.
          </p>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-8 mb-16">
          <div className="card text-center">
            <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Brain className="w-8 h-8 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold mb-2">Multiple LLM Providers</h3>
            <p className="text-gray-600">
              Switch between Gemini, Ollama, GPT4All, and more with dependency injection.
            </p>
          </div>

          <div className="card text-center">
            <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Mic className="w-8 h-8 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold mb-2">Voice Processing</h3>
            <p className="text-gray-600">
              Free STT/TTS with Vosk, Coqui TTS, and other open-source solutions.
            </p>
          </div>

          <div className="card text-center">
            <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <Database className="w-8 h-8 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold mb-2">Vector Search</h3>
            <p className="text-gray-600">
              ChromaDB, FAISS, and other vector databases for semantic search.
            </p>
          </div>

          <div className="card text-center">
            <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
              <MessageSquare className="w-8 h-8 text-primary-600" />
            </div>
            <h3 className="text-lg font-semibold mb-2">Modern UI</h3>
            <p className="text-gray-600">
              Beautiful React frontend with Tailwind CSS and real-time chat.
            </p>
          </div>
        </div>

        {/* CTA */}
        <div className="text-center">
          <Link
            to="/dashboard"
            className="btn-primary text-lg px-8 py-3 inline-flex items-center space-x-2"
          >
            <MessageSquare className="w-5 h-5" />
            <span>Start Chatting</span>
          </Link>
        </div>

        {/* Tech Stack */}
        <div className="mt-16">
          <h2 className="text-2xl font-bold text-center mb-8">Built With</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4 text-center">
            {[
              'Flask', 'React', 'Vite', 'Tailwind CSS',
              'ChromaDB', 'FAISS', 'Sentence Transformers',
              'Vosk', 'Coqui TTS', 'Gemini API', 'Ollama', 'Docker'
            ].map((tech) => (
              <div key={tech} className="bg-white rounded-lg p-4 shadow-sm">
                <span className="text-sm font-medium text-gray-700">{tech}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Home
