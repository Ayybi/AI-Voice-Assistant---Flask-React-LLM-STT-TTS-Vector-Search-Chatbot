import { useState, useCallback } from 'react'
import { api } from '../api/apiClient'

export const useChat = () => {
  const [messages, setMessages] = useState([])
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState(null)
  const [conversationId, setConversationId] = useState(null)

  const sendMessage = useCallback(async (message, context = null) => {
    setIsLoading(true)
    setError(null)

    try {
      // Add user message to chat
      const userMessage = {
        id: Date.now(),
        type: 'user',
        content: message,
        timestamp: new Date().toISOString(),
      }
      setMessages(prev => [...prev, userMessage])

      // Send to API
      const response = await api.chat(message, context, conversationId)
      
      // Add assistant response to chat
      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: response.data.response,
        timestamp: new Date().toISOString(),
        provider: response.data.provider,
      }
      setMessages(prev => [...prev, assistantMessage])

      // Update conversation ID if provided
      if (response.data.conversation_id) {
        setConversationId(response.data.conversation_id)
      }

      return assistantMessage
    } catch (err) {
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: err.response?.data?.message || 'An error occurred while sending the message',
        timestamp: new Date().toISOString(),
      }
      setMessages(prev => [...prev, errorMessage])
      setError(err.response?.data?.message || 'An error occurred')
      throw err
    } finally {
      setIsLoading(false)
    }
  }, [conversationId])

  const clearChat = useCallback(() => {
    setMessages([])
    setConversationId(null)
    setError(null)
  }, [])

  const sendAudioMessage = useCallback(async (audioFile) => {
    setIsLoading(true)
    setError(null)

    try {
      // Transcribe audio
      const transcriptionResponse = await api.speechToText(audioFile)
      const transcription = transcriptionResponse.data.transcription

      // Add transcription to chat
      const userMessage = {
        id: Date.now(),
        type: 'user',
        content: transcription,
        timestamp: new Date().toISOString(),
        isAudio: true,
      }
      setMessages(prev => [...prev, userMessage])

      // Send transcription to chat
      return await sendMessage(transcription)
    } catch (err) {
      const errorMessage = {
        id: Date.now(),
        type: 'error',
        content: err.response?.data?.message || 'An error occurred while processing audio',
        timestamp: new Date().toISOString(),
      }
      setMessages(prev => [...prev, errorMessage])
      setError(err.response?.data?.message || 'An error occurred')
      throw err
    } finally {
      setIsLoading(false)
    }
  }, [sendMessage])

  return {
    messages,
    isLoading,
    error,
    conversationId,
    sendMessage,
    sendAudioMessage,
    clearChat,
  }
}
