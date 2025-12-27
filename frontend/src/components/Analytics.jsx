import React, { useState, useEffect } from 'react'
import axios from 'axios'

// Configure axios instance with base URL
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
})
import { BarChart3, TrendingUp, Users, MessageSquare, AlertCircle, CheckCircle } from 'lucide-react'

function Analytics() {
  const [analytics, setAnalytics] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAnalytics()
    const interval = setInterval(loadAnalytics, 30000) // Refresh every 30 seconds
    return () => clearInterval(interval)
  }, [])

  const loadAnalytics = async () => {
    try {
      const response = await axios.get('/api/analytics/usage')
      setAnalytics(response.data)
    } catch (error) {
      console.error('Error loading analytics:', error)
    } finally {
      setLoading(false)
    }
  }

  const agentLabels = {
    customer_support: 'Customer Support',
    compliance: 'Compliance & Risk',
    loan: 'Loan & Credit',
    financial_guidance: 'Financial Guidance',
  }

  const agentColors = {
    customer_support: 'bg-blue-500',
    compliance: 'bg-red-500',
    loan: 'bg-green-500',
    financial_guidance: 'bg-purple-500',
  }

  if (loading) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="text-center py-12">
          <BarChart3 className="h-12 w-12 mx-auto animate-spin text-gray-400" />
          <p className="mt-4 text-gray-500">Loading analytics...</p>
        </div>
      </div>
    )
  }

  if (!analytics) {
    return (
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow-lg p-8 text-center">
          <AlertCircle className="h-12 w-12 mx-auto text-red-500 mb-4" />
          <p className="text-gray-600">Unable to load analytics data</p>
        </div>
      </div>
    )
  }

  const totalRequests = analytics.total_requests || 0
  const requestsByAgent = analytics.requests_by_agent || {}
  const maxRequests = Math.max(...Object.values(requestsByAgent), 1)

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-bank-primary to-bank-secondary p-6">
          <h1 className="text-2xl font-bold text-white">Analytics Dashboard</h1>
          <p className="text-blue-100 mt-1">Usage statistics and performance metrics</p>
        </div>

        {/* Stats Cards */}
        <div className="p-6 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-blue-600 font-medium">Total Requests</p>
                <p className="text-2xl font-bold text-blue-900 mt-1">{totalRequests}</p>
              </div>
              <MessageSquare className="h-8 w-8 text-blue-500" />
            </div>
          </div>

          <div className="bg-green-50 rounded-lg p-4 border border-green-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-green-600 font-medium">Active Agents</p>
                <p className="text-2xl font-bold text-green-900 mt-1">
                  {analytics.available_agents?.length || 0}
                </p>
              </div>
              <Users className="h-8 w-8 text-green-500" />
            </div>
          </div>

          <div className="bg-purple-50 rounded-lg p-4 border border-purple-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-purple-600 font-medium">Avg per Agent</p>
                <p className="text-2xl font-bold text-purple-900 mt-1">
                  {analytics.available_agents?.length
                    ? Math.round(totalRequests / analytics.available_agents.length)
                    : 0}
                </p>
              </div>
              <TrendingUp className="h-8 w-8 text-purple-500" />
            </div>
          </div>

          <div className="bg-orange-50 rounded-lg p-4 border border-orange-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-orange-600 font-medium">System Status</p>
                <p className="text-lg font-bold text-orange-900 mt-1 flex items-center gap-2">
                  <CheckCircle className="h-5 w-5" />
                  Operational
                </p>
              </div>
              <CheckCircle className="h-8 w-8 text-orange-500" />
            </div>
          </div>
        </div>

        {/* Agent Usage */}
        <div className="p-6 border-t">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Requests by Agent Type</h2>
          <div className="space-y-4">
            {Object.entries(requestsByAgent).map(([agentType, count]) => {
              const percentage = (count / maxRequests) * 100
              return (
                <div key={agentType} className="space-y-2">
                  <div className="flex justify-between items-center">
                    <div className="flex items-center gap-2">
                      <div className={`w-3 h-3 rounded-full ${agentColors[agentType]}`} />
                      <span className="text-sm font-medium text-gray-700">
                        {agentLabels[agentType] || agentType}
                      </span>
                    </div>
                    <span className="text-sm font-bold text-gray-900">{count}</span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className={`${agentColors[agentType]} h-2 rounded-full transition-all duration-500`}
                      style={{ width: `${percentage}%` }}
                    />
                  </div>
                </div>
              )
            })}

            {Object.keys(requestsByAgent).length === 0 && (
              <div className="text-center py-8 text-gray-500">
                <BarChart3 className="h-12 w-12 mx-auto mb-4 text-gray-400" />
                <p>No usage data available yet</p>
                <p className="text-sm mt-2">Start using the AI agents to see statistics</p>
              </div>
            )}
          </div>
        </div>

        {/* Knowledge Base Performance */}
        {analytics.knowledge_base_performance && (
          <div className="p-6 border-t">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Knowledge Base Performance</h2>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-blue-50 rounded-lg p-4 border border-blue-200">
                <p className="text-sm text-blue-600 font-medium">Avg Search Time</p>
                <p className="text-2xl font-bold text-blue-900 mt-1">
                  {(analytics.knowledge_base_performance.average_search_time * 1000).toFixed(0)}ms
                </p>
              </div>
              <div className="bg-green-50 rounded-lg p-4 border border-green-200">
                <p className="text-sm text-green-600 font-medium">Cache Hit Rate</p>
                <p className="text-2xl font-bold text-green-900 mt-1">
                  {(analytics.knowledge_base_performance.cache_hit_rate * 100).toFixed(1)}%
                </p>
              </div>
              <div className="bg-purple-50 rounded-lg p-4 border border-purple-200">
                <p className="text-sm text-purple-600 font-medium">Total Searches</p>
                <p className="text-2xl font-bold text-purple-900 mt-1">
                  {analytics.knowledge_base_performance.total_searches || 0}
                </p>
              </div>
              <div className="bg-orange-50 rounded-lg p-4 border border-orange-200">
                <p className="text-sm text-orange-600 font-medium">Cache Size</p>
                <p className="text-2xl font-bold text-orange-900 mt-1">
                  {analytics.knowledge_base_performance.cache_size || 0}
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Available Agents */}
        <div className="p-6 border-t bg-gray-50">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Available Agents</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
            {analytics.available_agents?.map((agent) => (
              <div
                key={agent}
                className="bg-white border border-gray-200 rounded-lg p-3 text-center"
              >
                <span className="text-sm font-medium text-gray-700">
                  {agentLabels[agent] || agent}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

export default Analytics

