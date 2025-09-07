import React, { useState, useRef, useEffect } from 'react'
import { Send, Mic, MicOff, Volume2, VolumeX } from 'lucide-react'
import { useChat } from '../hooks/useChat'
import AudioRecorder from './AudioRecorder'
import AudioPlayer from './AudioPlayer'

const ChatWindow = () => {
  const [inputMessage, setInputMessage] = useState('')
  const [isRecording, setIsRecording] = useState(false)
  const [audioUrl, setAudioUrl] = useState(null)
  const [isPlayingAudio, setIsPlayingAudio] = useState(false)
  const messagesEndRef = useRef(null)
  
  const { messages, isLoading, error, sendMessage, sendAudioMessage, clearChat } = useChat()

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSendMessage = async (e) => {
    e.preventDefault()
    if (!inputMessage.trim() || isLoading) return

    try {
      await sendMessage(inputMessage)
      setInputMessage('')
    } catch (err) {
      console.error('Error sending message:', err)
    }
  }

  const handleAudioRecorded = async (audioBlob) => {
    try {
      const audioFile = new File([audioBlob], 'recording.wav', { type: 'audio/wav' })
      await sendAudioMessage(audioFile)
    } catch (err) {
      console.error('Error processing audio:', err)
    }
  }

  const handlePlayResponse = async (text) => {
    if (isPlayingAudio) return

    try {
      setIsPlayingAudio(true)
      const response = await fetch('/api/v1/text-to-speech', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ text }),
      })

      if (response.ok) {
        const audioBlob = await response.blob()
        const url = URL.createObjectURL(audioBlob)
        setAudioUrl(url)
      }
    } catch (err) {
      console.error('Error generating speech:', err)
    } finally {
      setIsPlayingAudio(false)
    }
  }

  const formatTimestamp = (timestamp) => {
    return new Date(timestamp).toLocaleTimeString()
  }

  return (
    <div className="flex flex-col h-full max-w-4xl mx-auto">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 p-4">
        <div className="flex justify-between items-center">
          <h1 className="text-xl font-semibold text-gray-900">AI Voice Assistant</h1>
          <button
            onClick={clearChat}
            className="btn-secondary text-sm"
          >
            Clear Chat
          </button>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.length === 0 ? (
          <div className="text-center text-gray-500 mt-8">
            <p className="text-lg">Start a conversation with the AI assistant</p>
            <p className="text-sm mt-2">You can type a message or record audio</p>
          </div>
        ) : (
          messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                  message.type === 'user'
                    ? 'bg-primary-600 text-white'
                    : message.type === 'error'
                    ? 'bg-red-100 text-red-800'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                <p className="text-sm">{message.content}</p>
                <div className="flex items-center justify-between mt-2">
                  <span className="text-xs opacity-70">
                    {formatTimestamp(message.timestamp)}
                  </span>
                  {message.type === 'assistant' && (
                    <button
                      onClick={() => handlePlayResponse(message.content)}
                      disabled={isPlayingAudio}
                      className="ml-2 p-1 hover:bg-gray-200 rounded"
                    >
                      {isPlayingAudio ? (
                        <VolumeX className="w-4 h-4" />
                      ) : (
                        <Volume2 className="w-4 h-4" />
                      )}
                    </button>
                  )}
                </div>
                {message.provider && (
                  <span className="text-xs opacity-50 block mt-1">
                    via {message.provider}
                  </span>
                )}
              </div>
            </div>
          ))
        )}
        
        {isLoading && (
          <div className="flex justify-start">
            <div className="bg-gray-100 text-gray-900 px-4 py-2 rounded-lg">
              <div className="flex items-center space-x-2">
                <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-gray-600"></div>
                <span className="text-sm">Thinking...</span>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      {/* Audio Player */}
      {audioUrl && (
        <AudioPlayer
          audioUrl={audioUrl}
          onEnded={() => {
            setAudioUrl(null)
            URL.revokeObjectURL(audioUrl)
          }}
        />
      )}

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 p-4">
        <form onSubmit={handleSendMessage} className="flex space-x-2">
          <div className="flex-1 relative">
            <input
              type="text"
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              placeholder="Type your message or record audio..."
              className="input-field pr-12"
              disabled={isLoading}
            />
            <AudioRecorder
              onRecordingComplete={handleAudioRecorded}
              isRecording={isRecording}
              setIsRecording={setIsRecording}
              className="absolute right-2 top-1/2 transform -translate-y-1/2"
            />
          </div>
          <button
            type="submit"
            disabled={!inputMessage.trim() || isLoading}
            className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed"
          >
            <Send className="w-4 h-4" />
          </button>
        </form>
        
        {error && (
          <div className="mt-2 text-red-600 text-sm">
            {error}
          </div>
        )}
      </div>
    </div>
  )
}

export default ChatWindow
