import React, { useState, useRef, useEffect } from 'react'
import axios from 'axios'
import { Send, User, Bot, Loader2 } from 'lucide-react'

// Configure axios instance with base URL
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
})

const AGENT_TYPES = [
  { value: 'customer_support', label: 'Customer Support', color: 'bg-blue-100 text-blue-800' },
  { value: 'compliance', label: 'Compliance & Risk', color: 'bg-red-100 text-red-800' },
  { value: 'loan', label: 'Loan & Credit', color: 'bg-green-100 text-green-800' },
  { value: 'financial_guidance', label: 'Financial Guidance', color: 'bg-purple-100 text-purple-800' },
]

function ChatInterface() {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [selectedAgent, setSelectedAgent] = useState('customer_support')
  const [customerId, setCustomerId] = useState('CUST001')
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const sendMessage = async () => {
    if (!input.trim() || loading) return

    const userMessage = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const response = await apiClient.post('/api/chat', {
        message: input,
        agent_type: selectedAgent,
        customer_id: customerId,
      })

      const aiMessage = {
        role: 'assistant',
        content: response.data.response,
        agent_type: response.data.agent_type,
        confidence: response.data.confidence,
        sources: response.data.sources,
        suggested_actions: response.data.suggested_actions,
        timestamp: new Date().toISOString(),
      }

      setMessages((prev) => [...prev, aiMessage])
    } catch (error) {
      console.error('Error sending message:', error)
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        error: true,
        timestamp: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-bank-primary to-bank-secondary p-6">
          <h1 className="text-2xl font-bold text-white">AI Banking Support</h1>
          <p className="text-blue-100 mt-1">Intelligent assistance for banking operations</p>
        </div>

        {/* Agent Selection */}
        <div className="p-4 border-b bg-gray-50">
          <div className="flex flex-wrap gap-2 mb-3">
            <label className="text-sm font-medium text-gray-700 mr-2">Agent Type:</label>
            {AGENT_TYPES.map((agent) => (
              <button
                key={agent.value}
                onClick={() => setSelectedAgent(agent.value)}
                className={`px-3 py-1 rounded-full text-xs font-medium transition-colors ${
                  selectedAgent === agent.value
                    ? agent.color + ' ring-2 ring-offset-2 ring-gray-400'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
              >
                {agent.label}
              </button>
            ))}
          </div>
          <div className="flex items-center gap-2">
            <label className="text-sm font-medium text-gray-700">Customer ID:</label>
            <input
              type="text"
              value={customerId}
              onChange={(e) => setCustomerId(e.target.value)}
              className="px-3 py-1 border border-gray-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-bank-primary"
              placeholder="CUST001"
            />
          </div>
        </div>

        {/* Messages */}
        <div className="h-96 overflow-y-auto p-6 space-y-4 bg-gray-50">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 mt-20">
              <Bot className="h-12 w-12 mx-auto mb-4 text-gray-400" />
              <p>Start a conversation by typing a message below</p>
              <p className="text-sm mt-2">Select an agent type and enter a customer ID to begin</p>
            </div>
          )}

          {messages.map((message, index) => (
            <div
              key={index}
              className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`flex items-start gap-3 max-w-3xl ${
                  message.role === 'user' ? 'flex-row-reverse' : 'flex-row'
                }`}
              >
                <div
                  className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                    message.role === 'user'
                      ? 'bg-bank-primary text-white'
                      : 'bg-gray-200 text-gray-600'
                  }`}
                >
                  {message.role === 'user' ? (
                    <User className="h-5 w-5" />
                  ) : (
                    <Bot className="h-5 w-5" />
                  )}
                </div>
                <div
                  className={`rounded-lg px-4 py-2 ${
                    message.role === 'user'
                      ? 'bg-bank-primary text-white'
                      : 'bg-white border border-gray-200 text-gray-900'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{message.content}</p>
                  {message.role === 'assistant' && !message.error && (
                    <div className="mt-2 pt-2 border-t border-gray-200">
                      <div className="flex items-center gap-2 text-xs text-gray-500">
                        <span>Confidence: {(message.confidence * 100).toFixed(0)}%</span>
                        {message.agent_type && (
                          <span className="px-2 py-0.5 bg-gray-100 rounded">
                            {AGENT_TYPES.find((a) => a.value === message.agent_type)?.label}
                          </span>
                        )}
                      </div>
                      {message.sources && message.sources.length > 0 && (
                        <div className="mt-2 text-xs text-gray-500">
                          <span className="font-medium">Sources:</span>
                          <span className="ml-1">{message.sources.join(', ')}</span>
                        </div>
                      )}
                      {message.suggested_actions && message.suggested_actions.length > 0 && (
                        <div className="mt-2 flex flex-wrap gap-1">
                          {message.suggested_actions.map((action, idx) => (
                            <span
                              key={idx}
                              className="px-2 py-0.5 bg-blue-50 text-blue-700 rounded text-xs"
                            >
                              {action}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="flex items-center gap-3">
                <div className="w-8 h-8 rounded-full bg-gray-200 flex items-center justify-center">
                  <Bot className="h-5 w-5 text-gray-600" />
                </div>
                <div className="bg-white border border-gray-200 rounded-lg px-4 py-2">
                  <Loader2 className="h-5 w-5 animate-spin text-gray-400" />
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="p-4 border-t bg-white">
          <div className="flex gap-2">
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type your message... (Press Enter to send)"
              className="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-bank-primary resize-none"
              rows="2"
            />
            <button
              onClick={sendMessage}
              disabled={!input.trim() || loading}
              className="px-6 py-2 bg-bank-primary text-white rounded-lg hover:bg-bank-secondary disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
            >
              <Send className="h-5 w-5" />
              Send
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ChatInterface

