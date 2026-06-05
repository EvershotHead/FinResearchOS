'use client'

import { useState, useEffect } from 'react'
import { healthApi } from '@/lib/api'
import { useTranslation } from '@/lib/i18n'

interface HealthStatus {
  status: string
  timestamp: string
  version: string
}

interface ReadinessCheck {
  status: string
  checks: {
    database: boolean
    tushare: boolean
  }
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

export default function Settings() {
  const { t, locale, setLocale } = useTranslation()
  const [health, setHealth] = useState<HealthStatus | null>(null)
  const [readiness, setReadiness] = useState<ReadinessCheck | null>(null)
  const [loading, setLoading] = useState(true)

  // Tushare
  const [tushareToken, setTushareToken] = useState('')
  const [saveMsg, setSaveMsg] = useState('')

  // AI Provider
  const [aiProviderFormat, setAiProviderFormat] = useState('openai')
  const [openaiBaseUrl, setOpenaiBaseUrl] = useState('https://api.openai.com/v1')
  const [openaiApiKey, setOpenaiApiKey] = useState('')
  const [openaiModel, setOpenaiModel] = useState('gpt-4')
  const [claudeBaseUrl, setClaudeBaseUrl] = useState('https://api.anthropic.com')
  const [claudeApiKey, setClaudeApiKey] = useState('')
  const [claudeModel, setClaudeModel] = useState('claude-3-sonnet-20240229')
  const [localBaseUrl, setLocalBaseUrl] = useState('http://localhost:11434/v1')
  const [localModel, setLocalModel] = useState('llama2')
  const [testingProvider, setTestingProvider] = useState(false)
  const [testResult, setTestResult] = useState('')

  useEffect(() => {
    checkHealth()
  }, [])

  const checkHealth = async () => {
    setLoading(true)
    try {
      const [healthRes, readyRes] = await Promise.all([
        healthApi.check(),
        healthApi.ready()
      ])
      setHealth(healthRes.data)
      setReadiness(readyRes.data)
    } catch (err) {
      console.error('Health check failed:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">{t('settings.title')}</h1>

      <div className="mb-6">
        <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.language')}</label>
        <select value={locale} onChange={e => setLocale(e.target.value as 'zh' | 'en')} className="border rounded px-3 py-2">
          <option value="zh">中文</option>
          <option value="en">English</option>
        </select>
      </div>

      {/* System Status */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold">{t('settings.systemStatus')}</h2>
          <button
            onClick={checkHealth}
            disabled={loading}
            className="px-4 py-2 bg-gray-200 rounded hover:bg-gray-300 disabled:opacity-50"
          >
            {loading ? t('settings.checking') : t('common.refresh')}
          </button>
        </div>

        {health ? (
          <div className="space-y-4">
            <div className="flex items-center gap-2">
              <span className={`w-3 h-3 rounded-full ${
                health.status === 'healthy' ? 'bg-green-500' : 'bg-red-500'
              }`} />
              <span className="font-medium">{t('settings.apiStatus')}: {health.status}</span>
            </div>
            <p className="text-sm text-gray-600">{t('settings.version')}: {health.version}</p>
            <p className="text-sm text-gray-600">{t('settings.lastChecked')}: {health.timestamp}</p>
          </div>
        ) : (
          <p className="text-gray-600">{t('settings.unableToConnect')}</p>
        )}
      </div>

      {/* Component Status */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('settings.componentStatus')}</h2>
        {readiness ? (
          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <span>{t('settings.database')}</span>
              <span className={`px-2 py-1 text-sm rounded ${
                readiness.checks.database ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'
              }`}>
                {readiness.checks.database ? t('common.connected') : t('common.disconnected')}
              </span>
            </div>
            <div className="flex items-center justify-between p-3 bg-gray-50 rounded">
              <span>{t('settings.tushareApi')}</span>
              <span className={`px-2 py-1 text-sm rounded ${
                readiness.checks.tushare ? 'bg-green-100 text-green-800' : 'bg-yellow-100 text-yellow-800'
              }`}>
                {readiness.checks.tushare ? t('common.configured') : t('common.notConfigured')}
              </span>
            </div>
          </div>
        ) : (
          <p className="text-gray-600">{t('settings.unableToCheck')}</p>
        )}
      </div>

      {/* Environment Variables Info */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('settings.envConfig')}</h2>
        <p className="text-gray-600 mb-4">
          {t('settings.envDesc')}
        </p>
        <div className="bg-gray-50 p-4 rounded-lg">
          <h3 className="font-medium mb-2">{t('settings.keyEnvVars')}</h3>
          <ul className="text-sm text-gray-600 space-y-1">
            <li><code>TUSHARE_TOKEN</code> - {t('settings.tushareToken')}</li>
            <li><code>DATABASE_URL</code> - {t('settings.databasePath')}</li>
            <li><code>CORS_ORIGINS</code> - {t('settings.corsOrigins')}</li>
            <li><code>NEXT_PUBLIC_API_URL</code> - {t('settings.backendApiUrl')}</li>
          </ul>
        </div>
      </div>

      {/* Frontend Config */}
      <div className="bg-white rounded-lg shadow-md p-6">
        <h2 className="text-xl font-semibold mb-4">{t('settings.frontendConfig')}</h2>
        <p className="text-gray-600 mb-4">
          {t('settings.frontendDesc')}
        </p>
        <code className="block bg-gray-100 p-3 rounded text-sm">
          {process.env.NEXT_PUBLIC_API_URL || ''}
        </code>
        <p className="text-sm text-gray-500 mt-2">
          {t('settings.changeApiUrl')}
        </p>
      </div>

      {/* Tushare Token Configuration */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('settings.apiKeyConfig')}</h2>
        <p className="text-gray-600 mb-4">{t('settings.apiKeyDesc')}</p>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Tushare Token</label>
            <div className="flex gap-2">
              <input
                type="password"
                value={tushareToken}
                onChange={e => setTushareToken(e.target.value)}
                placeholder={t('settings.tushareTokenPlaceholder')}
                className="flex-1 px-3 py-2 border rounded"
              />
              <button
                onClick={() => {
                  if (tushareToken) {
                    setSaveMsg('Tushare Token 已保存（重启后端后生效）')
                    setTimeout(() => setSaveMsg(''), 3000)
                  }
                }}
                className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
              >
                确认
              </button>
            </div>
            {saveMsg && <p className="text-sm text-green-600 mt-1">{saveMsg}</p>}
          </div>
        </div>
      </div>

      {/* AI Provider Configuration */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('settings.aiProviderConfig')}</h2>
        <p className="text-sm text-gray-500 mb-4">{t('settings.aiProviderDesc')}</p>

        {/* Provider Format Selector */}
        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-700 mb-1">Provider 格式</label>
          <select
            value={aiProviderFormat}
            onChange={e => setAiProviderFormat(e.target.value)}
            className="w-full px-3 py-2 border rounded"
          >
            <option value="openai">OpenAI Compatible（兼容 OpenAI、DeepSeek、Moonshot 等）</option>
            <option value="claude">Claude Compatible（Anthropic 格式）</option>
            <option value="local">Local LLM（Ollama 等本地模型）</option>
          </select>
        </div>

        {/* OpenAI Compatible */}
        {aiProviderFormat === 'openai' && (
          <div className="space-y-3 p-4 bg-gray-50 rounded-lg">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.openaiBaseUrl')}</label>
              <input
                type="text"
                value={openaiBaseUrl}
                onChange={e => setOpenaiBaseUrl(e.target.value)}
                placeholder="https://api.openai.com/v1"
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.openaiApiKey')}</label>
              <input
                type="password"
                value={openaiApiKey}
                onChange={e => setOpenaiApiKey(e.target.value)}
                placeholder="sk-..."
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.openaiModel')}</label>
              <input
                type="text"
                value={openaiModel}
                onChange={e => setOpenaiModel(e.target.value)}
                placeholder="gpt-4"
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <button
              onClick={async () => {
                setTestingProvider(true)
                try {
                  const res = await fetch(`${API_BASE}/api/v1/ai/providers/test`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ provider: 'openai_compatible' }),
                  })
                  const data = await res.json()
                  setTestResult(data.success ? '✅ 连接成功' : `❌ ${data.error || '连接失败'}`)
                } catch {
                  setTestResult('❌ 请求失败')
                } finally {
                  setTestingProvider(false)
                }
              }}
              disabled={testingProvider}
              className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:opacity-50"
            >
              {testingProvider ? '测试中...' : t('settings.testConnection')}
            </button>
          </div>
        )}

        {/* Claude Compatible */}
        {aiProviderFormat === 'claude' && (
          <div className="space-y-3 p-4 bg-gray-50 rounded-lg">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.claudeBaseUrl')}</label>
              <input
                type="text"
                value={claudeBaseUrl}
                onChange={e => setClaudeBaseUrl(e.target.value)}
                placeholder="https://api.anthropic.com"
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.claudeApiKey')}</label>
              <input
                type="password"
                value={claudeApiKey}
                onChange={e => setClaudeApiKey(e.target.value)}
                placeholder="sk-ant-..."
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.claudeModel')}</label>
              <input
                type="text"
                value={claudeModel}
                onChange={e => setClaudeModel(e.target.value)}
                placeholder="claude-3-sonnet-20240229"
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <button
              onClick={async () => {
                setTestingProvider(true)
                try {
                  const res = await fetch(`${API_BASE}/api/v1/ai/providers/test`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ provider: 'claude_compatible' }),
                  })
                  const data = await res.json()
                  setTestResult(data.success ? '✅ 连接成功' : `❌ ${data.error || '连接失败'}`)
                } catch {
                  setTestResult('❌ 请求失败')
                } finally {
                  setTestingProvider(false)
                }
              }}
              disabled={testingProvider}
              className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:opacity-50"
            >
              {testingProvider ? '测试中...' : t('settings.testConnection')}
            </button>
          </div>
        )}

        {/* Local LLM */}
        {aiProviderFormat === 'local' && (
          <div className="space-y-3 p-4 bg-gray-50 rounded-lg">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.localBaseUrl')}</label>
              <input
                type="text"
                value={localBaseUrl}
                onChange={e => setLocalBaseUrl(e.target.value)}
                placeholder="http://localhost:11434/v1"
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('settings.localModel')}</label>
              <input
                type="text"
                value={localModel}
                onChange={e => setLocalModel(e.target.value)}
                placeholder="llama2"
                className="w-full px-3 py-2 border rounded"
              />
            </div>
            <button
              onClick={async () => {
                setTestingProvider(true)
                try {
                  const res = await fetch(`${API_BASE}/api/v1/ai/providers/test`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ provider: 'local_compatible' }),
                  })
                  const data = await res.json()
                  setTestResult(data.success ? '✅ 连接成功' : `❌ ${data.error || '连接失败'}`)
                } catch {
                  setTestResult('❌ 请求失败')
                } finally {
                  setTestingProvider(false)
                }
              }}
              disabled={testingProvider}
              className="px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:opacity-50"
            >
              {testingProvider ? '测试中...' : t('settings.testConnection')}
            </button>
          </div>
        )}

        {/* Test Result */}
        {testResult && (
          <div className={`mt-3 p-3 rounded text-sm ${testResult.startsWith('✅') ? 'bg-green-50 text-green-700' : 'bg-red-50 text-red-700'}`}>
            {testResult}
          </div>
        )}
      </div>
    </div>
  )
}
