'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface Run {
  run_id: string
  module: string
  run_type: string
  title: string
  status: string
  created_at: string
  summary: Record<string, unknown>
}

const STATUS_COLORS: Record<string, string> = {
  success: 'bg-green-100 text-green-800',
  failed: 'bg-red-100 text-red-800',
  running: 'bg-blue-100 text-blue-800',
}

export default function RunsPage() {
  const [runs, setRuns] = useState<Run[]>([])
  const [loading, setLoading] = useState(true)
  const [filterModule, setFilterModule] = useState('')
  const [filterStatus, setFilterStatus] = useState('')
  const [filterQuery, setFilterQuery] = useState('')

  const { t } = useTranslation()

  useEffect(() => {
    fetchRuns()
  }, [])

  const fetchRuns = async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams()
      if (filterModule) params.set('module', filterModule)
      if (filterStatus) params.set('status', filterStatus)
      if (filterQuery) params.set('query', filterQuery)
      const res = await fetch(`${API_BASE}/api/v1/portal/runs?${params}`)
      const data = await res.json()
      setRuns(data.runs || [])
    } catch (e) {
      console.error('Failed to fetch runs:', e)
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-500">{t('common.loading')}</div>

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-6">
        <a href="/portal" className="text-blue-500 hover:underline text-sm">{t('common.backToPortal')}</a>
        <h1 className="text-3xl font-bold mt-2">{t('runs.title')}</h1>
        <p className="text-gray-500 mt-1">{t('runs.subtitle')}</p>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <div className="flex items-center space-x-4">
          <input type="text" placeholder={t('runs.searchRuns')} value={filterQuery} onChange={e => setFilterQuery(e.target.value)} className="flex-1 border rounded px-3 py-2" />
          <select value={filterModule} onChange={e => setFilterModule(e.target.value)} className="border rounded px-3 py-2">
            <option value="">{t('common.allModules')}</option>
            <option value="backtestlab">BacktestLab</option>
            <option value="macrolab">MacroLab</option>
            <option value="factorlab">FactorLab</option>
            <option value="portfoliolab">PortfolioLab</option>
            <option value="eventlab">EventLab</option>
          </select>
          <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)} className="border rounded px-3 py-2">
            <option value="">{t('common.allStatus')}</option>
            <option value="success">{t('common.success')}</option>
            <option value="failed">{t('common.failed')}</option>
          </select>
          <button onClick={fetchRuns} className="px-4 py-2 bg-blue-500 text-white rounded">{t('common.filter')}</button>
        </div>
      </div>

      {/* Runs List */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left px-4 py-3">{t('runs.runId')}</th>
              <th className="text-left px-4 py-3">{t('runs.module')}</th>
              <th className="text-left px-4 py-3">{t('runs.titleCol')}</th>
              <th className="text-left px-4 py-3">{t('runs.status')}</th>
              <th className="text-left px-4 py-3">{t('runs.createdAt')}</th>
            </tr>
          </thead>
          <tbody>
            {runs.map(run => (
              <tr key={run.run_id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-3 font-mono text-xs">{run.run_id}</td>
                <td className="px-4 py-3">{run.module}</td>
                <td className="px-4 py-3">{run.title}</td>
                <td className="px-4 py-3"><span className={`px-2 py-0.5 rounded text-xs ${STATUS_COLORS[run.status] || 'bg-gray-100'}`}>{run.status}</span></td>
                <td className="px-4 py-3 text-xs">{new Date(run.created_at).toLocaleString('zh-CN')}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {runs.length === 0 && <div className="text-center py-8 text-gray-500">{t('runs.noRuns')}</div>}
      </div>
    </div>
  )
}
