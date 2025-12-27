import React, { useState, useEffect } from 'react'
import axios from 'axios'
import { Search, Plus, FileText, Trash2, Upload, X, Loader2, CheckCircle } from 'lucide-react'

// Configure axios instance with base URL
// Use empty string for relative URLs (CloudFront will proxy /api/* to backend)
const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_URL || '',
})

function KnowledgeBase() {
  const [documents, setDocuments] = useState([])
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState([])
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [uploadProgress, setUploadProgress] = useState({ filename: '', progress: 0, status: '' })
  const [showUploadModal, setShowUploadModal] = useState(false)
  const [newDoc, setNewDoc] = useState({
    title: '',
    content: '',
    category: 'general',
    tags: '',
  })

  const categories = ['general', 'policies', 'procedures', 'regulations', 'products', 'faq']

  useEffect(() => {
    loadDocuments()
  }, [])

  const loadDocuments = async () => {
    try {
      const response = await apiClient.get('/api/knowledge-base/documents')
      setDocuments(response.data.documents)
    } catch (error) {
      console.error('Error loading documents:', error)
    }
  }

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([])
      return
    }

    setLoading(true)
    try {
      const response = await apiClient.get('/api/knowledge-base/search', {
        params: { query: searchQuery, limit: 10 },
      })
      setSearchResults(response.data.results)
    } catch (error) {
      console.error('Error searching:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleUpload = async (e) => {
    e.preventDefault()
    try {
      await apiClient.post('/api/knowledge-base/upload', {
        title: newDoc.title,
        content: newDoc.content,
        category: newDoc.category,
        tags: newDoc.tags.split(',').map((t) => t.trim()).filter((t) => t),
      })
      setShowUploadModal(false)
      setNewDoc({ title: '', content: '', category: 'general', tags: '' })
      loadDocuments()
    } catch (error) {
      console.error('Error uploading document:', error)
      alert('Error uploading document')
    }
  }

  const handleFileUpload = async (e) => {
    const file = e.target.files[0]
    if (!file) return

    // Check file size (10MB limit)
    const MAX_SIZE = 10 * 1024 * 1024 // 10MB
    if (file.size > MAX_SIZE) {
      alert(`File size (${(file.size / 1024 / 1024).toFixed(2)} MB) exceeds maximum allowed size (10 MB)`)
      e.target.value = ''
      return
    }

    setUploading(true)
    setUploadProgress({
      filename: file.name,
      progress: 0,
      status: 'Uploading...'
    })

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('category', newDoc.category)
      formData.append('tags', newDoc.tags)

      const response = await apiClient.post('/api/knowledge-base/upload-file', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          )
          setUploadProgress(prev => ({
            ...prev,
            progress: percentCompleted,
            status: `Uploading... ${percentCompleted}%`
          }))
        },
        timeout: 300000 // 5 minutes timeout for large files
      })

      setUploadProgress({
        filename: file.name,
        progress: 100,
        status: `Uploaded! Split into ${response.data.chunks_created} chunks`
      })

      // Wait a bit to show success message
      setTimeout(() => {
        loadDocuments()
        setUploading(false)
        setUploadProgress({ filename: '', progress: 0, status: '' })
        e.target.value = ''
        setShowUploadModal(false)
      }, 2000)
    } catch (error) {
      console.error('Error uploading file:', error)
      setUploadProgress({
        filename: file.name,
        progress: 0,
        status: error.response?.data?.detail || 'Error uploading file'
      })
      setUploading(false)
      setTimeout(() => {
        setUploadProgress({ filename: '', progress: 0, status: '' })
        e.target.value = ''
      }, 3000)
    }
  }

  const handleDelete = async (docId) => {
    if (!confirm('Are you sure you want to delete this document?')) return

    try {
      await apiClient.delete(`/api/knowledge-base/${docId}`)
      loadDocuments()
    } catch (error) {
      console.error('Error deleting document:', error)
    }
  }

  const displayResults = searchResults.length > 0 ? searchResults : documents

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="bg-white rounded-lg shadow-lg overflow-hidden">
        {/* Header */}
        <div className="bg-gradient-to-r from-bank-primary to-bank-secondary p-6">
          <div className="flex justify-between items-center">
            <div>
              <h1 className="text-2xl font-bold text-white">Knowledge Base</h1>
              <p className="text-blue-100 mt-1">Centralized repository for banking information</p>
            </div>
            <button
              onClick={() => setShowUploadModal(true)}
              className="px-4 py-2 bg-white text-bank-primary rounded-lg hover:bg-blue-50 transition-colors flex items-center gap-2"
            >
              <Plus className="h-5 w-5" />
              Add Document
            </button>
          </div>
        </div>

        {/* Search */}
        <div className="p-6 border-b bg-gray-50">
          <div className="flex gap-2">
            <div className="flex-1 relative">
              <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleSearch()}
                placeholder="Search knowledge base..."
                className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-bank-primary"
              />
            </div>
            <button
              onClick={handleSearch}
              className="px-6 py-2 bg-bank-primary text-white rounded-lg hover:bg-bank-secondary transition-colors"
            >
              Search
            </button>
          </div>
        </div>

        {/* Documents List */}
        <div className="p-6">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900">
              {searchResults.length > 0 ? 'Search Results' : 'All Documents'}
            </h2>
            <span className="text-sm text-gray-500">{displayResults.length} documents</span>
          </div>

          <div className="space-y-4">
            {displayResults.map((doc) => (
              <div
                key={doc.id}
                className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow"
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <FileText className="h-5 w-5 text-gray-400" />
                      <h3 className="text-lg font-semibold text-gray-900">{doc.title}</h3>
                      <span className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-xs">
                        {doc.category}
                      </span>
                    </div>
                    <p className="text-gray-600 text-sm mb-2">
                      {doc.content_preview || doc.content?.substring(0, 200)}...
                    </p>
                    {doc.tags && doc.tags.length > 0 && (
                      <div className="flex flex-wrap gap-1">
                        {doc.tags.map((tag, idx) => (
                          <span
                            key={idx}
                            className="px-2 py-0.5 bg-blue-50 text-blue-700 rounded text-xs"
                          >
                            {tag}
                          </span>
                        ))}
                      </div>
                    )}
                    {doc.distance !== undefined && (
                      <p className="text-xs text-gray-500 mt-2">Relevance: {(1 - doc.distance).toFixed(2)}</p>
                    )}
                  </div>
                  <button
                    onClick={() => handleDelete(doc.id)}
                    className="ml-4 p-2 text-red-600 hover:bg-red-50 rounded transition-colors"
                  >
                    <Trash2 className="h-5 w-5" />
                  </button>
                </div>
              </div>
            ))}

            {displayResults.length === 0 && !loading && (
              <div className="text-center py-12 text-gray-500">
                <FileText className="h-12 w-12 mx-auto mb-4 text-gray-400" />
                <p>No documents found</p>
                <p className="text-sm mt-2">Add a document to get started</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Upload Modal */}
      {showUploadModal && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-bold text-gray-900">Add Document</h2>
              <button
                onClick={() => setShowUploadModal(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <X className="h-6 w-6" />
              </button>
            </div>

            <form onSubmit={handleUpload} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Title</label>
                <input
                  type="text"
                  value={newDoc.title}
                  onChange={(e) => setNewDoc({ ...newDoc, title: e.target.value })}
                  required
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-bank-primary"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Category</label>
                <select
                  value={newDoc.category}
                  onChange={(e) => setNewDoc({ ...newDoc, category: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-bank-primary"
                >
                  {categories.map((cat) => (
                    <option key={cat} value={cat}>
                      {cat.charAt(0).toUpperCase() + cat.slice(1)}
                    </option>
                  ))}
                </select>
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Content
                </label>
                <textarea
                  value={newDoc.content}
                  onChange={(e) => setNewDoc({ ...newDoc, content: e.target.value })}
                  required
                  rows="8"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-bank-primary"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Tags (comma-separated)
                </label>
                <input
                  type="text"
                  value={newDoc.tags}
                  onChange={(e) => setNewDoc({ ...newDoc, tags: e.target.value })}
                  placeholder="policy, banking, compliance"
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-bank-primary"
                />
              </div>

              {/* Upload Progress */}
              {uploading && (
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <div className="flex items-center gap-3 mb-2">
                    <Loader2 className="h-5 w-5 animate-spin text-blue-600" />
                    <div className="flex-1">
                      <p className="text-sm font-medium text-blue-900">{uploadProgress.filename}</p>
                      <p className="text-xs text-blue-700">{uploadProgress.status}</p>
                    </div>
                  </div>
                  <div className="w-full bg-blue-200 rounded-full h-2">
                    <div
                      className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                      style={{ width: `${uploadProgress.progress}%` }}
                    />
                  </div>
                </div>
              )}

              <div className="flex gap-4">
                <button
                  type="submit"
                  disabled={uploading}
                  className="flex-1 px-4 py-2 bg-bank-primary text-white rounded-lg hover:bg-bank-secondary transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed"
                >
                  Upload Text
                </button>
                <label className="flex-1 px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors cursor-pointer text-center flex items-center justify-center gap-2 disabled:bg-gray-100 disabled:cursor-not-allowed">
                  {uploading ? (
                    <>
                      <Loader2 className="h-5 w-5 animate-spin" />
                      Uploading...
                    </>
                  ) : (
                    <>
                      <Upload className="h-5 w-5" />
                      Upload File (max 10MB)
                    </>
                  )}
                  <input
                    type="file"
                    onChange={handleFileUpload}
                    className="hidden"
                    accept=".txt,.md,.pdf,.doc,.docx"
                    disabled={uploading}
                  />
                </label>
                <button
                  type="button"
                  onClick={() => {
                    if (!uploading) {
                      setShowUploadModal(false)
                      setUploadProgress({ filename: '', progress: 0, status: '' })
                    }
                  }}
                  disabled={uploading}
                  className="px-4 py-2 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 transition-colors disabled:bg-gray-100 disabled:cursor-not-allowed"
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}

export default KnowledgeBase

