'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface Module {
  module_id: string
  name: string
  display_name: string
  description: string
  path: string
  category: string
  icon?: string
}

interface Dashboard {
  system_status: { status: string; environment: string; uptime_seconds?: number; version?: string }
  modules: Module[]
  recent_runs: Array<{ run_id: string; module: string; title: string; status: string; created_at: string }>
  recent_reports: Array<{ report_id: string; title: string; module?: string; created_at: string }>
  recent_projects: Array<{ project_id: string; title: string; status: string }>
  recent_activity: Array<{ activity_id: string; activity_type: string; title: string; module?: string; created_at: string }>
  notifications: Array<{ notification_id: string; level: string; title: string; message: string; read: boolean }>
  quick_actions: Array<{ action_id: string; label: string; module: string; path?: string }>
  metrics_summary: Record<string, Record<string, number>>
  warnings: string[]
}

const STATUS_COLORS: Record<string, string> = {
  healthy: 'text-green-600 bg-green-50',
  degraded: 'text-yellow-600 bg-yellow-50',
  unhealthy: 'text-red-600 bg-red-50',
  success: 'text-green-600 bg-green-50',
  failed: 'text-red-600 bg-red-50',
  running: 'text-blue-600 bg-blue-50',
}

const MODULE_ICONS: Record<string, string> = {
  datahub: '📊',
  asset_terminal: '📈',
  factorlab: '🔬',
  eventlab: '⚡',
  macrolab: '🌍',
  portfoliolab: '🥧',
  backtestlab: '📉',
  reportlab: '📄',
  aicopilot: '🤖',
  workspace: '📁',
  automation: '⏰',
  operations: '⚙️',
}

export default function PortalPage() {
  const { t } = useTranslation()
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState<Array<{ result_id: string; result_type: string; title: string; description?: string; path?: string }>>([])

  useEffect(() => {
    fetchDashboard()
  }, [])

  const fetchDashboard = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/api/v1/portal/dashboard`)
      const data = await res.json()
      setDashboard(data)
    } catch (e) {
      console.error('Failed to fetch dashboard:', e)
    } finally {
      setLoading(false)
    }
  }

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setSearchResults([])
      return
    }
    try {
      const res = await fetch(`${API_BASE}/api/v1/portal/search?q=${encodeURIComponent(searchQuery)}`)
      const data = await res.json()
      setSearchResults(data.results || [])
    } catch (e) {
      console.error('Search failed:', e)
    }
  }

  const formatUptime = (seconds?: number) => {
    if (!seconds) return '-'
    const hours = Math.floor(seconds / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    if (hours > 24) return `${Math.floor(hours / 24)}d ${hours % 24}h`
    return `${hours}h ${minutes}m`
  }

  const groupedModules = dashboard?.modules.reduce((acc, mod) => {
    const cat = mod.category
    if (!acc[cat]) acc[cat] = []
    acc[cat].push(mod)
    return acc
  }, {} as Record<string, Module[]>) || {}

  if (loading) {
    return <div className="flex items-center justify-center h-screen text-gray-500">{t('common.loading')}</div>
  }

  const researchFlowStages = [
    t('portal.dataAcquisition'),
    t('portal.researchAnalysis'),
    t('portal.strategyBacktest'),
    t('portal.reportAi'),
    t('portal.projectManagement'),
    t('portal.automation'),
    t('portal.ops'),
  ]

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold">{t('portal.title')}</h1>
        <p className="text-gray-500 mt-1">{t('portal.subtitle')}</p>
      </div>

      {/* System Status Bar */}
      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-6">
            <div className="flex items-center space-x-2">
              <span className={`px-2 py-0.5 rounded text-sm ${STATUS_COLORS[dashboard?.system_status?.status || '']}`}>
                {dashboard?.system_status?.status === 'healthy' ? '✅' : '⚠️'} {dashboard?.system_status?.status}
              </span>
            </div>
            <div className="text-sm text-gray-500">
              {t('portal.uptime')} {formatUptime(dashboard?.system_status?.uptime_seconds)}
            </div>
            <div className="text-sm text-gray-500">
              {t('portal.version')} {dashboard?.system_status?.version || '-'}
            </div>
            <div className="text-sm text-gray-500">
              {t('portal.environment')} {dashboard?.system_status?.environment || '-'}
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-500">🔔 {dashboard?.notifications?.filter(n => !n.read).length || 0} {t('portal.unread')}</span>
          </div>
        </div>
      </div>

      {/* Global Search */}
      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <div className="flex items-center space-x-4">
          <input
            type="text"
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && handleSearch()}
            placeholder={t('portal.globalSearch')}
            className="flex-1 border rounded-lg px-4 py-2 text-lg"
          />
          <button onClick={handleSearch} className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">{t('portal.search')}</button>
        </div>
        {searchResults.length > 0 && (
          <div className="mt-4 border-t pt-4">
            <h3 className="text-sm font-medium text-gray-500 mb-2">{t('portal.searchResults')} ({searchResults.length})</h3>
            <div className="space-y-2">
              {searchResults.map(r => (
                <a key={r.result_id} href={r.path || '#'} className="block p-2 hover:bg-gray-50 rounded">
                  <div className="font-medium">{r.title}</div>
                  <div className="text-sm text-gray-500">{r.description}</div>
                </a>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Warnings */}
      {dashboard?.warnings && dashboard.warnings.length > 0 && (
        <div className="bg-yellow-50 rounded-lg p-4 mb-6">
          {dashboard.warnings.map((w, i) => (
            <div key={i} className="text-yellow-700 text-sm">⚠️ {w}</div>
          ))}
        </div>
      )}

      <div className="grid grid-cols-3 gap-6">
        {/* Left Column - Modules & Quick Actions */}
        <div className="col-span-2 space-y-6">
          {/* Module Cards by Category */}
          {Object.entries(groupedModules).map(([category, modules]) => (
            <div key={category} className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">{category}</h2>
              <div className="grid grid-cols-3 gap-3">
                {modules.map(mod => (
                  <a key={mod.module_id} href={mod.path} className="p-4 border rounded-lg hover:border-blue-300 hover:bg-blue-50 transition-colors">
                    <div className="flex items-center space-x-2 mb-2">
                      <span className="text-xl">{MODULE_ICONS[mod.module_id] || '📊'}</span>
                      <span className="font-medium">{mod.display_name}</span>
                    </div>
                    <p className="text-xs text-gray-500 line-clamp-2">{mod.description}</p>
                  </a>
                ))}
              </div>
            </div>
          ))}

          {/* Research Flow Map */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold mb-4">{t('portal.researchFlow')}</h2>
            <div className="flex items-center justify-between space-x-2">
              {researchFlowStages.map((stage, i) => (
                <div key={stage} className="flex items-center">
                  <div className="px-3 py-2 bg-blue-50 rounded text-sm text-center">
                    {stage}
                  </div>
                  {i < 6 && <span className="mx-2 text-gray-400">→</span>}
                </div>
              ))}
            </div>
          </div>

          {/* Recent Runs */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">{t('portal.recentRuns')}</h2>
              <a href="/runs" className="text-blue-500 text-sm hover:underline">{t('portal.viewAll')}</a>
            </div>
            {dashboard?.recent_runs && dashboard.recent_runs.length > 0 ? (
              <div className="space-y-2">
                {dashboard.recent_runs.map(run => (
                  <div key={run.run_id} className="flex items-center justify-between p-2 border-b">
                    <div>
                      <span className="font-medium">{run.title}</span>
                      <span className="text-xs text-gray-400 ml-2">{run.module}</span>
                    </div>
                    <span className={`px-2 py-0.5 rounded text-xs ${STATUS_COLORS[run.status] || ''}`}>{run.status}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-sm">{t('portal.noRuns')}</p>
            )}
          </div>

          {/* Recent Activity */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold mb-4">{t('portal.recentActivity')}</h2>
            {dashboard?.recent_activity && dashboard.recent_activity.length > 0 ? (
              <div className="space-y-2">
                {dashboard.recent_activity.slice(0, 10).map(act => (
                  <div key={act.activity_id} className="flex items-start space-x-3 py-2 border-b">
                    <span className="text-xs text-gray-400 w-24 flex-shrink-0">{new Date(act.created_at).toLocaleString('zh-CN')}</span>
                    <span className="text-xs text-gray-500 w-20 flex-shrink-0">{act.module}</span>
                    <span className="text-sm">{act.title}</span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-sm">{t('portal.noActivity')}</p>
            )}
          </div>
        </div>

        {/* Right Column - Quick Actions, Notifications, Projects */}
        <div className="space-y-6">
          {/* Quick Actions */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold mb-4">{t('portal.quickActions')}</h2>
            <div className="space-y-2">
              {dashboard?.quick_actions?.slice(0, 10).map(action => (
                <a key={action.action_id} href={action.path || '#'} className="block px-3 py-2 text-sm hover:bg-gray-50 rounded">
                  {action.label}
                </a>
              ))}
            </div>
          </div>

          {/* Notifications */}
          <div className="bg-white rounded-lg shadow p-6">
            <h2 className="text-lg font-semibold mb-4">{t('portal.notifications')}</h2>
            {dashboard?.notifications && dashboard.notifications.length > 0 ? (
              <div className="space-y-2">
                {dashboard.notifications.slice(0, 5).map(n => (
                  <div key={n.notification_id} className={`p-2 rounded text-sm ${n.level === 'error' ? 'bg-red-50 text-red-700' : n.read ? 'bg-gray-50 text-gray-500' : 'bg-blue-50 text-blue-700'}`}>
                    <div className="font-medium">{n.title}</div>
                    <div className="text-xs mt-1">{n.message}</div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-sm">{t('portal.noNotifications')}</p>
            )}
          </div>

          {/* Recent Projects */}
          <div className="bg-white rounded-lg shadow p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">{t('portal.researchProjects')}</h2>
              <a href="/workspace" className="text-blue-500 text-sm hover:underline">{t('portal.viewAll')}</a>
            </div>
            {dashboard?.recent_projects && dashboard.recent_projects.length > 0 ? (
              <div className="space-y-2">
                {dashboard.recent_projects.map(proj => (
                  <a key={proj.project_id} href={`/workspace/${proj.project_id}`} className="block p-2 hover:bg-gray-50 rounded border-b">
                    <div className="font-medium text-sm">{proj.title}</div>
                    <div className="text-xs text-gray-500">{proj.status}</div>
                  </a>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-sm">{t('portal.noProjects')}</p>
            )}
          </div>

          {/* Metrics Summary */}
          {dashboard?.metrics_summary?.api && (
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-lg font-semibold mb-4">{t('portal.apiMetrics')}</h2>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between"><span className="text-gray-500">{t('portal.totalRequests')}</span><span>{dashboard.metrics_summary.api.requests_total || 0}</span></div>
                <div className="flex justify-between"><span className="text-gray-500">{t('portal.errorRate')}</span><span>{((dashboard.metrics_summary.api.error_rate || 0) * 100).toFixed(2)}%</span></div>
                <div className="flex justify-between"><span className="text-gray-500">{t('portal.p95Latency')}</span><span>{dashboard.metrics_summary.api.p95_latency_ms || 0}ms</span></div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Footer */}
      <div className="mt-8 text-center text-xs text-gray-400">
        {t('common.riskDisclaimer')}
      </div>
    </div>
  )
}
