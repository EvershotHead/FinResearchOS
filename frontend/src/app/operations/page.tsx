'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface HealthCheck {
  service_name: string
  status: string
  latency_ms?: number
  message?: string
}

interface SystemHealth {
  status: string
  uptime_seconds?: number
  version?: string
  environment: string
  services: HealthCheck[]
  warnings: string[]
}

interface MetricsSummary {
  api: Record<string, number>
  automation: Record<string, number>
  data_quality: Record<string, number>
  ai: Record<string, number>
  reports: Record<string, number>
  analysis: Record<string, number>
}

interface ConfigStatus {
  environment: string
  debug: boolean
  single_user_mode: boolean
  required: Array<{ name: string; configured: boolean; masked_value?: string }>
  optional: Array<{ name: string; configured: boolean; masked_value?: string }>
  warnings: string[]
}

const STATUS_COLORS: Record<string, string> = {
  healthy: 'text-green-600 bg-green-50',
  degraded: 'text-yellow-600 bg-yellow-50',
  unhealthy: 'text-red-600 bg-red-50',
  ok: 'text-green-600 bg-green-50',
}

const STATUS_ICONS: Record<string, string> = {
  healthy: '✅',
  degraded: '⚠️',
  unhealthy: '❌',
  ok: '✅',
}

export default function OperationsPage() {
  const [health, setHealth] = useState<SystemHealth | null>(null)
  const [metrics, setMetrics] = useState<MetricsSummary | null>(null)
  const [config, setConfig] = useState<ConfigStatus | null>(null)
  const [logs, setLogs] = useState<Array<{ timestamp: string; level: string; message: string; module?: string }>>([])
  const [audit, setAudit] = useState<Array<{ created_at: string; action: string; resource_type: string; outcome: string; module?: string }>>([])
  const [backups, setBackups] = useState<Array<{ backup_id: string; backup_type: string; status: string; created_at: string; size_bytes?: number }>>([])
  const [diagnostics, setDiagnostics] = useState<string>('')
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')

  // Filters
  const [logLevel, setLogLevel] = useState('')
  const [logModule, setLogModule] = useState('')

  const { t } = useTranslation()

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [healthRes, metricsRes, configRes, logsRes, auditRes, backupsRes] = await Promise.all([
        fetch(`${API_BASE}/api/v1/ops/health`),
        fetch(`${API_BASE}/api/v1/ops/metrics/summary`),
        fetch(`${API_BASE}/api/v1/ops/config/status`),
        fetch(`${API_BASE}/api/v1/ops/logs?limit=50`),
        fetch(`${API_BASE}/api/v1/ops/audit?limit=50`),
        fetch(`${API_BASE}/api/v1/ops/backups`),
      ])

      const healthData = await healthRes.json()
      const metricsData = await metricsRes.json()
      const configData = await configRes.json()
      const logsData = await logsRes.json()
      const auditData = await auditRes.json()
      const backupsData = await backupsRes.json()

      setHealth(healthData)
      setMetrics(metricsData)
      setConfig(configData)
      setLogs(logsData.logs || [])
      setAudit(auditData.events || [])
      setBackups(backupsData.backups || [])
    } catch (e) {
      console.error('Failed to fetch ops data:', e)
    } finally {
      setLoading(false)
    }
  }

  const createBackup = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/ops/backups`, { method: 'POST' })
      if (res.ok) {
        fetchData()
      }
    } catch (e) {
      console.error('Failed to create backup:', e)
    }
  }

  const generateDiagnostics = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/ops/diagnostics`, { method: 'POST' })
      const data = await res.json()
      setDiagnostics(data.content_markdown || '')
    } catch (e) {
      console.error('Failed to generate diagnostics:', e)
    }
  }

  const formatUptime = (seconds?: number) => {
    if (!seconds) return '-'
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    if (hours > 0) return `${hours}h ${minutes}m`
    return `${minutes}m`
  }

  const formatBytes = (bytes?: number) => {
    if (!bytes) return '-'
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  if (loading) {
    return <div className="flex items-center justify-center h-screen text-gray-500">{t('common.loading')}</div>
  }

  const tabs = [
    { key: 'overview', label: t('operations.overview') },
    { key: 'health', label: t('operations.healthCheck') },
    { key: 'metrics', label: t('operations.metrics') },
    { key: 'logs', label: t('operations.logs') },
    { key: 'audit', label: t('operations.audit') },
    { key: 'config', label: t('operations.config') },
    { key: 'backups', label: t('operations.backups') },
    { key: 'diagnostics', label: t('operations.diagnostics') },
  ]

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold">{t('operations.title')}</h1>
        <p className="text-gray-500 mt-1">{t('operations.subtitle')}</p>
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 border-b mb-6">
        {tabs.map(tab => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 text-sm font-medium ${activeTab === tab.key ? 'border-b-2 border-blue-500 text-blue-600' : 'text-gray-600 hover:text-gray-900'}`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {/* Status Cards */}
          <div className="grid grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <div className="text-sm text-gray-500">{t('operations.systemStatus')}</div>
              <div className={`text-2xl font-bold ${STATUS_COLORS[health?.status || '']}`}>
                {STATUS_ICONS[health?.status || '']} {health?.status}
              </div>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <div className="text-sm text-gray-500">{t('operations.uptime')}</div>
              <div className="text-2xl font-bold">{formatUptime(health?.uptime_seconds)}</div>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <div className="text-sm text-gray-500">{t('operations.apiRequests')}</div>
              <div className="text-2xl font-bold">{metrics?.api?.requests_total || 0}</div>
              <div className="text-xs text-gray-400">{t('operations.errorRate')} {((metrics?.api?.error_rate || 0) * 100).toFixed(2)}%</div>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <div className="text-sm text-gray-500">{t('operations.automationTasks')}</div>
              <div className="text-2xl font-bold">{metrics?.automation?.runs_total || 0}</div>
              <div className="text-xs text-gray-400">{t('operations.successRate')} {((metrics?.automation?.success_rate || 0) * 100).toFixed(1)}%</div>
            </div>
          </div>

          {/* Service Status */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">{t('operations.serviceStatus')}</h3>
            <div className="grid grid-cols-4 gap-3">
              {health?.services?.map(svc => (
                <div key={svc.service_name} className={`p-3 rounded-lg ${STATUS_COLORS[svc.status] || 'bg-gray-50'}`}>
                  <div className="font-medium">{svc.service_name}</div>
                  <div className="text-sm">{svc.status}</div>
                  {svc.latency_ms && <div className="text-xs">{svc.latency_ms}ms</div>}
                </div>
              ))}
            </div>
          </div>

          {/* API Metrics */}
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">{t('operations.apiMetrics')}</h3>
            <div className="grid grid-cols-6 gap-4 text-center">
              <div>
                <div className="text-2xl font-bold">{metrics?.api?.p50_latency_ms || 0}ms</div>
                <div className="text-xs text-gray-500">{t('operations.p50Latency')}</div>
              </div>
              <div>
                <div className="text-2xl font-bold">{metrics?.api?.p95_latency_ms || 0}ms</div>
                <div className="text-xs text-gray-500">{t('operations.p95Latency')}</div>
              </div>
              <div>
                <div className="text-2xl font-bold">{metrics?.api?.p99_latency_ms || 0}ms</div>
                <div className="text-xs text-gray-500">{t('operations.p99Latency')}</div>
              </div>
              <div>
                <div className="text-2xl font-bold">{metrics?.api?.errors_total || 0}</div>
                <div className="text-xs text-gray-500">{t('operations.totalErrors')}</div>
              </div>
              <div>
                <div className="text-2xl font-bold">{metrics?.api?.slow_requests_total || 0}</div>
                <div className="text-xs text-gray-500">{t('operations.slowRequests')}</div>
              </div>
              <div>
                <div className="text-2xl font-bold">{metrics?.reports?.generated_total || 0}</div>
                <div className="text-xs text-gray-500">{t('operations.reportGeneration')}</div>
              </div>
            </div>
          </div>

          {/* Warnings */}
          {health?.warnings && health.warnings.length > 0 && (
            <div className="bg-yellow-50 rounded-lg p-4">
              <h3 className="font-semibold text-yellow-800 mb-2">{t('operations.warnings')}</h3>
              {health.warnings.map((w, i) => (
                <div key={i} className="text-yellow-700 text-sm">⚠️ {w}</div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Health Tab */}
      {activeTab === 'health' && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="font-semibold text-lg mb-4">{t('operations.healthCheckDetails')}</h3>
          <div className="space-y-3">
            {health?.services?.map(svc => (
              <div key={svc.service_name} className="flex items-center justify-between p-3 border rounded-lg">
                <div>
                  <span className="font-medium">{svc.service_name}</span>
                  {svc.message && <span className="text-sm text-gray-500 ml-2">({svc.message})</span>}
                </div>
                <div className="flex items-center space-x-3">
                  {svc.latency_ms && <span className="text-sm text-gray-500">{svc.latency_ms}ms</span>}
                  <span className={`px-3 py-1 rounded-full text-sm ${STATUS_COLORS[svc.status]}`}>
                    {STATUS_ICONS[svc.status]} {svc.status}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Metrics Tab */}
      {activeTab === 'metrics' && metrics && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">{t('operations.apiMetrics')}</h3>
            <div className="grid grid-cols-2 gap-4">
              {Object.entries(metrics.api).map(([key, value]) => (
                <div key={key} className="flex justify-between p-2 border-b">
                  <span className="text-gray-600">{key}</span>
                  <span className="font-mono">{typeof value === 'number' ? (key.includes('rate') ? (value * 100).toFixed(2) + '%' : value) : value}</span>
                </div>
              ))}
            </div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">自动化任务指标</h3>
            <div className="grid grid-cols-2 gap-4">
              {Object.entries(metrics.automation).map(([key, value]) => (
                <div key={key} className="flex justify-between p-2 border-b">
                  <span className="text-gray-600">{key}</span>
                  <span className="font-mono">{typeof value === 'number' ? (key.includes('rate') ? (value * 100).toFixed(2) + '%' : value) : value}</span>
                </div>
              ))}
            </div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">分析指标</h3>
            <div className="grid grid-cols-2 gap-4">
              {Object.entries(metrics.analysis).map(([key, value]) => (
                <div key={key} className="flex justify-between p-2 border-b">
                  <span className="text-gray-600">{key}</span>
                  <span className="font-mono">{String(value)}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Logs Tab */}
      {activeTab === 'logs' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-lg">{t('operations.logs')}</h3>
            <div className="flex space-x-2">
              <select value={logLevel} onChange={e => setLogLevel(e.target.value)} className="border rounded px-2 py-1 text-sm">
                <option value="">{t('operations.allLevels')}</option>
                <option value="ERROR">ERROR</option>
                <option value="WARNING">WARNING</option>
                <option value="INFO">INFO</option>
                <option value="DEBUG">DEBUG</option>
              </select>
              <input
                type="text"
                placeholder={t('operations.moduleFilter')}
                value={logModule}
                onChange={e => setLogModule(e.target.value)}
                className="border rounded px-2 py-1 text-sm"
              />
            </div>
          </div>
          <div className="max-h-96 overflow-y-auto">
            {logs
              .filter(l => !logLevel || l.level === logLevel)
              .filter(l => !logModule || (l.module || '').includes(logModule))
              .map((log, i) => (
                <div key={i} className="flex items-start space-x-3 py-2 border-b text-sm">
                  <span className="text-xs text-gray-400 w-32 flex-shrink-0">{new Date(log.timestamp).toLocaleString('zh-CN')}</span>
                  <span className={`w-16 flex-shrink-0 font-mono ${log.level === 'ERROR' ? 'text-red-600' : log.level === 'WARNING' ? 'text-yellow-600' : 'text-gray-600'}`}>{log.level}</span>
                  <span className="flex-1">{log.message}</span>
                  {log.module && <span className="text-xs text-gray-400">{log.module}</span>}
                </div>
              ))}
            {logs.length === 0 && <div className="text-center py-8 text-gray-500">{t('operations.noLogs')}</div>}
          </div>
        </div>
      )}

      {/* Audit Tab */}
      {activeTab === 'audit' && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="font-semibold text-lg mb-4">{t('operations.auditLog')}</h3>
          <div className="max-h-96 overflow-y-auto">
            {audit.length === 0 ? (
              <div className="text-center py-8 text-gray-500">{t('operations.noAuditRecords')}</div>
            ) : (
              <table className="w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="text-left px-3 py-2">{t('operations.time')}</th>
                    <th className="text-left px-3 py-2">{t('operations.action')}</th>
                    <th className="text-left px-3 py-2">{t('operations.resourceType')}</th>
                    <th className="text-left px-3 py-2">{t('operations.module')}</th>
                    <th className="text-left px-3 py-2">{t('operations.result')}</th>
                  </tr>
                </thead>
                <tbody>
                  {audit.map((evt, i) => (
                    <tr key={i} className="border-t">
                      <td className="px-3 py-2 text-xs">{new Date(evt.created_at).toLocaleString('zh-CN')}</td>
                      <td className="px-3 py-2">{evt.action}</td>
                      <td className="px-3 py-2">{evt.resource_type}</td>
                      <td className="px-3 py-2">{evt.module || '-'}</td>
                      <td className="px-3 py-2">
                        <span className={`px-2 py-0.5 rounded text-xs ${evt.outcome === 'success' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                          {evt.outcome}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
        </div>
      )}

      {/* Config Tab */}
      {activeTab === 'config' && config && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">{t('operations.envConfig')}</h3>
            <div className="grid grid-cols-3 gap-4 mb-4">
              <div className="p-3 bg-gray-50 rounded">
                <div className="text-sm text-gray-500">环境</div>
                <div className="font-medium">{config.environment}</div>
              </div>
              <div className="p-3 bg-gray-50 rounded">
                <div className="text-sm text-gray-500">{t('operations.debug')}</div>
                <div className="font-medium">{config.debug ? '⚠️ 开启' : '✅ 关闭'}</div>
              </div>
              <div className="p-3 bg-gray-50 rounded">
                <div className="text-sm text-gray-500">{t('operations.singleUserMode')}</div>
                <div className="font-medium">{config.single_user_mode ? t('operations.yes') : t('operations.no')}</div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">{t('operations.requiredConfig')}</h3>
            {config.required.map(item => (
              <div key={item.name} className="flex items-center justify-between p-2 border-b">
                <span>{item.name}</span>
                <span className={item.configured ? 'text-green-600' : 'text-red-600'}>
                  {item.configured ? `✅ ${item.masked_value}` : `❌ ${t('common.notConfigured')}`}
                </span>
              </div>
            ))}
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">{t('operations.optionalConfig')}</h3>
            {config.optional.map(item => (
              <div key={item.name} className="flex items-center justify-between p-2 border-b">
                <span>{item.name}</span>
                <span className={item.configured ? 'text-green-600' : 'text-gray-400'}>
                  {item.configured ? `✅ ${item.masked_value}` : `⚪ ${t('common.notConfigured')}`}
                </span>
              </div>
            ))}
          </div>

          {config.warnings.length > 0 && (
            <div className="bg-yellow-50 rounded-lg p-4">
              <h3 className="font-semibold text-yellow-800 mb-2">{t('operations.configWarnings')}</h3>
              {config.warnings.map((w, i) => (
                <div key={i} className="text-yellow-700 text-sm">⚠️ {w}</div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Backups Tab */}
      {activeTab === 'backups' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-lg">{t('operations.backup')}</h3>
            <button onClick={createBackup} className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">{t('operations.createBackup')}</button>
          </div>
          {backups.length === 0 ? (
            <div className="text-center py-8 text-gray-500">{t('operations.noBackups')}</div>
          ) : (
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="text-left px-3 py-2">{t('operations.backupId')}</th>
                  <th className="text-left px-3 py-2">{t('operations.type')}</th>
                  <th className="text-left px-3 py-2">{t('operations.status')}</th>
                  <th className="text-left px-3 py-2">{t('operations.size')}</th>
                  <th className="text-left px-3 py-2">{t('operations.createdAt')}</th>
                </tr>
              </thead>
              <tbody>
                {backups.map(b => (
                  <tr key={b.backup_id} className="border-t">
                    <td className="px-3 py-2 font-mono text-xs">{b.backup_id}</td>
                    <td className="px-3 py-2">{b.backup_type}</td>
                    <td className="px-3 py-2">
                      <span className={`px-2 py-0.5 rounded text-xs ${b.status === 'success' ? 'bg-green-100 text-green-700' : b.status === 'failed' ? 'bg-red-100 text-red-700' : 'bg-gray-100 text-gray-600'}`}>
                        {b.status}
                      </span>
                    </td>
                    <td className="px-3 py-2">{formatBytes(b.size_bytes)}</td>
                    <td className="px-3 py-2 text-xs">{new Date(b.created_at).toLocaleString('zh-CN')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      )}

      {/* Diagnostics Tab */}
      {activeTab === 'diagnostics' && (
        <div className="space-y-4">
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold text-lg">{t('operations.systemDiagnostics')}</h3>
              <button onClick={generateDiagnostics} className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">{t('operations.generateDiagnostics')}</button>
            </div>
            <p className="text-sm text-gray-500 mb-4">{t('operations.diagnosticsDesc')}</p>
          </div>
          {diagnostics && (
            <div className="bg-white rounded-lg shadow p-6">
              <h4 className="font-medium mb-2">{t('operations.diagnosticsReport')}</h4>
              <pre className="text-sm bg-gray-50 p-4 rounded-lg max-h-96 overflow-y-auto whitespace-pre-wrap">{diagnostics}</pre>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
