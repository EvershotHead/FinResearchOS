'use client'

import { useState, useEffect, useRef } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface Message {
  message_id: string
  role: string
  content: string
  provider?: string
  model?: string
  tool_calls?: Array<{ tool_name: string; status: string; summary: Record<string, unknown> }>
  citations?: Array<{ source: string; section?: string }>
  created_at: string
}

interface Conversation {
  conversation_id: string
  title: string
  updated_at: string
  last_message_preview?: string
  message_count: number
}

interface ToolCall {
  tool_name: string
  status: string
  summary: Record<string, unknown>
  latency_ms?: number
}

interface Citation {
  source: string
  section?: string
  content_preview?: string
  score?: number
}

interface SuggestedAction {
  label: string
  action: string
  payload: Record<string, unknown>
}

const SUGGESTED_QUESTIONS = [
  '解释最近一次回测结果',
  '分析当前组合的主要风险',
  '解释 momentum_20 因子的 ICIR',
  '根据 MacroLab 结果生成宏观摘要',
  '用 sample 数据跑一个动量轮动回测',
  '生成一份组合风险备忘录',
]

export default function CopilotPage() {
  const { t } = useTranslation()
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [currentConversation, setCurrentConversation] = useState<string | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [provider, setProvider] = useState('mock')
  const [providers, setProviders] = useState<Array<{ name: string; display_name: string; available: boolean; requires_api_key?: boolean }>>([])
  const [useTools, setUseTools] = useState(true)
  const [useRag, setUseRag] = useState(true)
  const [showSettings, setShowSettings] = useState(false)
  const [showToolTrace, setShowToolTrace] = useState<string | null>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    fetchProviders()
    fetchConversations()
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const fetchProviders = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/ai/providers`)
      const data = await res.json()
      setProviders(data.providers || [])
    } catch (e) {
      console.error('Failed to fetch providers:', e)
    }
  }

  const fetchConversations = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/ai/conversations`)
      const data = await res.json()
      setConversations(data.conversations || [])
    } catch (e) {
      console.error('Failed to fetch conversations:', e)
    }
  }

  const loadConversation = async (conversationId: string) => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/ai/conversations/${conversationId}/messages`)
      const data = await res.json()
      setMessages(data.messages || [])
      setCurrentConversation(conversationId)
    } catch (e) {
      console.error('Failed to load conversation:', e)
    }
  }

  const sendMessage = async (text?: string) => {
    const messageText = text || input.trim()
    if (!messageText || loading) return

    setInput('')
    setLoading(true)

    // Add user message to UI immediately
    const userMsg: Message = {
      message_id: `temp_${Date.now()}`,
      role: 'user',
      content: messageText,
      created_at: new Date().toISOString(),
    }
    setMessages(prev => [...prev, userMsg])

    try {
      const res = await fetch(`${API_BASE}/api/v1/ai/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          conversation_id: currentConversation,
          message: messageText,
          provider,
          use_tools: useTools,
          use_rag: useRag,
        }),
      })

      if (!res.ok) {
        throw new Error('Chat request failed')
      }

      const data = await res.json()

      // Update conversation ID if new
      if (!currentConversation) {
        setCurrentConversation(data.conversation_id)
      }

      // Add assistant message
      const assistantMsg: Message = {
        message_id: data.message_id,
        role: 'assistant',
        content: data.answer,
        provider: data.provider,
        model: data.model,
        tool_calls: data.tool_calls,
        citations: data.citations,
        created_at: new Date().toISOString(),
      }
      setMessages(prev => [...prev, assistantMsg])

      // Refresh conversations list
      fetchConversations()
    } catch (e) {
      const errorMsg: Message = {
        message_id: `error_${Date.now()}`,
        role: 'assistant',
        content: t('copilot.errorOccurred'),
        created_at: new Date().toISOString(),
      }
      setMessages(prev => [...prev, errorMsg])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const newConversation = () => {
    setCurrentConversation(null)
    setMessages([])
  }

  const deleteConversation = async (conversationId: string) => {
    try {
      await fetch(`${API_BASE}/api/v1/ai/conversations/${conversationId}`, {
        method: 'DELETE',
      })
      if (currentConversation === conversationId) {
        setCurrentConversation(null)
        setMessages([])
      }
      fetchConversations()
    } catch (e) {
      console.error('Failed to delete conversation:', e)
    }
  }

  const reindexRag = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/ai/rag/reindex`, {
        method: 'POST',
      })
      const data = await res.json()
      alert(t('copilot.indexComplete').replace('{count}', String(data.n_chunks)))
    } catch (e) {
      alert(t('copilot.indexFailed'))
    }
  }

  const formatTime = (isoString: string) => {
    try {
      const date = new Date(isoString)
      return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
    } catch {
      return ''
    }
  }

  return (
    <div className="flex h-screen bg-gray-50">
      {/* Left Sidebar - Conversations */}
      <div className="w-64 bg-white border-r flex flex-col">
        <div className="p-4 border-b">
          <button
            onClick={newConversation}
            className="w-full bg-blue-500 text-white py-2 rounded-lg hover:bg-blue-600"
          >
            {t('copilot.newConversation')}
          </button>
        </div>
        <div className="flex-1 overflow-y-auto">
          {conversations.map(conv => (
            <div
              key={conv.conversation_id}
              className={`p-3 border-b cursor-pointer hover:bg-gray-50 ${
                currentConversation === conv.conversation_id ? 'bg-blue-50' : ''
              }`}
              onClick={() => loadConversation(conv.conversation_id)}
            >
              <div className="text-sm font-medium truncate">{conv.title}</div>
              <div className="text-xs text-gray-500 mt-1">
                {conv.message_count} {t('copilot.messages')}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Main Chat Area */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <div className="bg-white border-b p-4 flex items-center justify-between">
          <div>
            <h1 className="text-xl font-bold">{t('copilot.title')}</h1>
            <p className="text-sm text-gray-500">
              {t('copilot.subtitle')}
            </p>
          </div>
          <div className="flex items-center space-x-4">
            <select
              value={provider}
              onChange={e => setProvider(e.target.value)}
              className="text-sm border rounded px-2 py-1"
            >
              {providers.map(p => (
                <option key={p.name} value={p.name}>
                  {p.display_name}
                </option>
              ))}
            </select>
            <button
              onClick={() => setShowSettings(!showSettings)}
              className="text-gray-500 hover:text-gray-700"
            >
              ⚙️
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.length === 0 && (
            <div className="text-center py-12">
              <div className="text-6xl mb-4">🤖</div>
              <h2 className="text-xl font-semibold mb-2">{t('copilot.welcomeTitle')}</h2>
              <p className="text-gray-500 mb-6">
                {t('copilot.welcomeDesc')}
              </p>
              <div className="grid grid-cols-2 gap-3 max-w-lg mx-auto">
                {SUGGESTED_QUESTIONS.map((q, i) => (
                  <button
                    key={i}
                    onClick={() => sendMessage(q)}
                    className="text-left p-3 bg-white rounded-lg border hover:border-blue-300 hover:bg-blue-50 text-sm"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((msg, i) => (
            <div
              key={msg.message_id || i}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-3xl rounded-lg p-4 ${
                  msg.role === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-white border'
                }`}
              >
                {/* Message content */}
                <div className="whitespace-pre-wrap">{msg.content}</div>

                {/* Tool calls */}
                {msg.tool_calls && msg.tool_calls.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-200">
                    <button
                      onClick={() => setShowToolTrace(showToolTrace === msg.message_id ? null : msg.message_id)}
                      className="text-xs text-gray-500 hover:text-gray-700"
                    >
                      🔧 {t('copilot.toolCalls')} ({msg.tool_calls.length})
                    </button>
                    {showToolTrace === msg.message_id && (
                      <div className="mt-2 space-y-2">
                        {msg.tool_calls.map((tc, j) => (
                          <div key={j} className="text-xs bg-gray-50 p-2 rounded">
                            <div className="font-medium">{tc.tool_name}</div>
                            <div className="text-gray-500">
                              {t('copilot.status')} {tc.status === 'success' ? '✅' : '❌'} {tc.status}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {/* Citations */}
                {msg.citations && msg.citations.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-200">
                    <div className="text-xs text-gray-500 mb-1">📚 {t('copilot.citations')}</div>
                    {msg.citations.map((cit, j) => (
                      <div key={j} className="text-xs text-blue-600">
                        {cit.source}{cit.section ? ` / ${cit.section}` : ''}
                      </div>
                    ))}
                  </div>
                )}

                {/* Provider info */}
                {msg.provider && (
                  <div className="mt-2 text-xs text-gray-400">
                    {msg.provider}{msg.model ? ` (${msg.model})` : ''}
                  </div>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <div className="bg-white border rounded-lg p-4">
                <div className="flex items-center space-x-2">
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-500"></div>
                  <span className="text-gray-500">{t('copilot.thinking')}</span>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="bg-white border-t p-4">
          <div className="flex items-center space-x-2 mb-2">
            <label className="flex items-center text-xs text-gray-500">
              <input
                type="checkbox"
                checked={useTools}
                onChange={e => setUseTools(e.target.checked)}
                className="mr-1"
              />
              {t('copilot.useTools')}
            </label>
            <label className="flex items-center text-xs text-gray-500">
              <input
                type="checkbox"
                checked={useRag}
                onChange={e => setUseRag(e.target.checked)}
                className="mr-1"
              />
              {t('copilot.useKnowledgeBase')}
            </label>
            <button
              onClick={reindexRag}
              className="text-xs text-blue-500 hover:text-blue-700"
            >
              {t('copilot.rebuildIndex')}
            </button>
          </div>
          <div className="flex space-x-2">
            <textarea
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={t('copilot.inputPlaceholder')}
              className="flex-1 border rounded-lg px-4 py-2 resize-none focus:outline-none focus:border-blue-500"
              rows={2}
              disabled={loading}
            />
            <button
              onClick={() => sendMessage()}
              disabled={loading || !input.trim()}
              className="bg-blue-500 text-white px-6 rounded-lg hover:bg-blue-600 disabled:opacity-50"
            >
              {t('copilot.send')}
            </button>
          </div>
          <div className="mt-2 text-xs text-gray-400 text-center">
            {t('copilot.disclaimer')}
          </div>
        </div>
      </div>

      {/* Right Panel - Context & Tools */}
      {showSettings && (
        <div className="w-80 bg-white border-l p-4 overflow-y-auto">
          <h3 className="font-semibold mb-4">{t('copilot.settings')}</h3>

          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('copilot.aiProvider')}</label>
              <select
                value={provider}
                onChange={e => setProvider(e.target.value)}
                className="w-full border rounded px-3 py-2"
              >
                {providers.map(p => (
                  <option key={p.name} value={p.name}>
                    {p.display_name} {!p.available && `(${t('copilot.notAvailable')})`}
                  </option>
                ))}
              </select>
            </div>

            <div className="pt-4 border-t">
              <h4 className="text-sm font-medium text-gray-700 mb-2">{t('copilot.providerInfo')}</h4>
              {providers.filter(p => p.name === provider).map(p => (
                <div key={p.name} className="text-sm text-gray-600">
                  <div>{t('copilot.providerStatus')} {p.available ? '✅ 可用' : '❌ 不可用'}</div>
                  <div>{t('copilot.requiresApiKey')} {p.requires_api_key ? '是' : '否'}</div>
                </div>
              ))}
            </div>

            <div className="pt-4 border-t">
              <h4 className="text-sm font-medium text-gray-700 mb-2">{t('copilot.toolCallLog')}</h4>
              <p className="text-xs text-gray-500">
                {t('copilot.toolCallLogDesc')}
              </p>
            </div>

            <div className="pt-4 border-t">
              <h4 className="text-sm font-medium text-gray-700 mb-2">{t('copilot.knowledgeBase')}</h4>
              <p className="text-xs text-gray-500 mb-2">
                {t('copilot.knowledgeBaseDesc')}
              </p>
              <button
                onClick={reindexRag}
                className="text-sm text-blue-500 hover:text-blue-700"
              >
                {t('copilot.rebuildKnowledgeBase')}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
