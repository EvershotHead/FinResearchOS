'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface DemoStatus {
  demo_ready: boolean
  sample_data_exists: boolean
  workspace_project_exists: boolean
  recent_runs_count: number
  recent_reports_count: number
  warnings: string[]
}

export default function DemoPage() {
  const [status, setStatus] = useState<DemoStatus | null>(null)
  const [loading, setLoading] = useState(true)
  const [pipelineResult, setPipelineResult] = useState<string | null>(null)

  const { t } = useTranslation()

  useEffect(() => {
    fetchStatus()
  }, [])

  const fetchStatus = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/api/v1/portal/demo/status`)
      const data = await res.json()
      setStatus(data)
    } catch (e) {
      console.error('Failed to fetch demo status:', e)
    } finally {
      setLoading(false)
    }
  }

  const setupDemo = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/portal/demo/setup`, { method: 'POST' })
      const data = await res.json()
      alert(data.message || 'Demo setup complete')
      fetchStatus()
    } catch (e) {
      console.error('Failed to setup demo:', e)
    }
  }

  const runPipeline = async () => {
    try {
      setPipelineResult(t('demo.running'))
      const res = await fetch(`${API_BASE}/api/v1/portal/demo/run-sample-pipeline`, { method: 'POST' })
      const data = await res.json()
      setPipelineResult(`状态: ${data.status}, Run ID: ${data.run_id || '-'}`)
      fetchStatus()
    } catch (e) {
      setPipelineResult(t('demo.runFailed'))
    }
  }

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-500">{t('common.loading')}</div>

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-6">
        <a href="/portal" className="text-blue-500 hover:underline text-sm">{t('common.backToPortal')}</a>
        <h1 className="text-3xl font-bold mt-2">{t('demo.title')}</h1>
        <p className="text-gray-500 mt-1">{t('demo.subtitle')}</p>
      </div>

      {/* Status */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">{t('demo.demoStatus')}</h2>
        <div className="grid grid-cols-3 gap-4">
          <div className="p-3 bg-gray-50 rounded">
            <div className="text-sm text-gray-500">{t('demo.sampleData')}</div>
            <div className={status?.sample_data_exists ? 'text-green-600' : 'text-red-600'}>
              {status?.sample_data_exists ? `✅ ${t('demo.ready')}` : `❌ ${t('demo.notGenerated')}`}
            </div>
          </div>
          <div className="p-3 bg-gray-50 rounded">
            <div className="text-sm text-gray-500">{t('demo.workspaceProject')}</div>
            <div className={status?.workspace_project_exists ? 'text-green-600' : 'text-gray-500'}>
              {status?.workspace_project_exists ? `✅ ${t('demo.exists')}` : `⚪ ${t('demo.notCreated')}`}
            </div>
          </div>
          <div className="p-3 bg-gray-50 rounded">
            <div className="text-sm text-gray-500">{t('demo.recentRuns')}</div>
            <div className="font-medium">{status?.recent_runs_count || 0} {t('demo.times')}</div>
          </div>
        </div>
        {status?.warnings && status.warnings.length > 0 && (
          <div className="mt-4 p-3 bg-yellow-50 rounded">
            {status.warnings.map((w, i) => <div key={i} className="text-yellow-700 text-sm">⚠️ {w}</div>)}
          </div>
        )}
      </div>

      {/* Demo Actions */}
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h2 className="text-lg font-semibold mb-4">{t('demo.demoActions')}</h2>
        <div className="grid grid-cols-2 gap-4">
          <button onClick={setupDemo} className="p-4 border rounded-lg hover:bg-blue-50 text-left">
            <div className="font-medium">{t('demo.generateSampleData')}</div>
            <div className="text-sm text-gray-500">{t('demo.generateSampleDataDesc')}</div>
          </button>
          <button onClick={runPipeline} className="p-4 border rounded-lg hover:bg-blue-50 text-left">
            <div className="font-medium">{t('demo.runSamplePipeline')}</div>
            <div className="text-sm text-gray-500">{t('demo.runSamplePipelineDesc')}</div>
          </button>
          <a href="/workspace" className="p-4 border rounded-lg hover:bg-blue-50">
            <div className="font-medium">{t('demo.openDemoWorkspace')}</div>
            <div className="text-sm text-gray-500">{t('demo.openDemoWorkspaceDesc')}</div>
          </a>
          <a href="/backtestlab" className="p-4 border rounded-lg hover:bg-blue-50">
            <div className="font-medium">{t('demo.runSampleBacktest')}</div>
            <div className="text-sm text-gray-500">{t('demo.runSampleBacktestDesc')}</div>
          </a>
          <a href="/copilot" className="p-4 border rounded-lg hover:bg-blue-50">
            <div className="font-medium">{t('demo.letCopilotSummarize')}</div>
            <div className="text-sm text-gray-500">{t('demo.letCopilotSummarizeDesc')}</div>
          </a>
          <a href="/operations" className="p-4 border rounded-lg hover:bg-blue-50">
            <div className="font-medium">{t('demo.viewSystemStatus')}</div>
            <div className="text-sm text-gray-500">{t('demo.viewSystemStatusDesc')}</div>
          </a>
        </div>
        {pipelineResult && (
          <div className="mt-4 p-3 bg-blue-50 rounded text-blue-700">{pipelineResult}</div>
        )}
      </div>

      {/* Research Flow */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-lg font-semibold mb-4">{t('demo.researchFlowDemo')}</h2>
        <div className="flex items-center justify-between">
          {[t('demo.steps.0'), t('demo.steps.1'), t('demo.steps.2'), t('demo.steps.3'), t('demo.steps.4'), t('demo.steps.5')].map((step, i) => (
            <div key={step} className="flex items-center">
              <div className="px-4 py-2 bg-blue-50 rounded text-sm font-medium">{step}</div>
              {i < 5 && <span className="mx-3 text-gray-400 text-xl">→</span>}
            </div>
          ))}
        </div>
        <p className="text-sm text-gray-500 mt-4">
          {t('demo.pipelineDesc')}
        </p>
      </div>

      <div className="mt-8 text-center text-xs text-gray-400">
        {t('common.riskDisclaimer')}
      </div>
    </div>
  )
}
