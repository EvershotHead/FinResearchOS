'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface Report {
  report_id: string
  report_type: string
  title: string
  module?: string
  created_at: string
  format: string
}

export default function ReportsPage() {
  const [reports, setReports] = useState<Report[]>([])
  const [loading, setLoading] = useState(true)

  const { t } = useTranslation()

  useEffect(() => {
    fetchReports()
  }, [])

  const fetchReports = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/api/v1/portal/reports`)
      const data = await res.json()
      setReports(data.reports || [])
    } catch (e) {
      console.error('Failed to fetch reports:', e)
    } finally {
      setLoading(false)
    }
  }

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-500">{t('common.loading')}</div>

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-6">
        <a href="/portal" className="text-blue-500 hover:underline text-sm">{t('common.backToPortal')}</a>
        <h1 className="text-3xl font-bold mt-2">{t('reports.title')}</h1>
        <p className="text-gray-500 mt-1">{t('reports.subtitle')}</p>
      </div>

      <div className="bg-white rounded-lg shadow overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left px-4 py-3">{t('reports.reportId')}</th>
              <th className="text-left px-4 py-3">{t('reports.type')}</th>
              <th className="text-left px-4 py-3">{t('reports.titleCol')}</th>
              <th className="text-left px-4 py-3">{t('reports.module')}</th>
              <th className="text-left px-4 py-3">{t('reports.format')}</th>
              <th className="text-left px-4 py-3">{t('reports.createdAt')}</th>
            </tr>
          </thead>
          <tbody>
            {reports.map(r => (
              <tr key={r.report_id} className="border-t hover:bg-gray-50">
                <td className="px-4 py-3 font-mono text-xs">{r.report_id}</td>
                <td className="px-4 py-3">{r.report_type}</td>
                <td className="px-4 py-3">{r.title}</td>
                <td className="px-4 py-3">{r.module || '-'}</td>
                <td className="px-4 py-3">{r.format}</td>
                <td className="px-4 py-3 text-xs">{new Date(r.created_at).toLocaleString('zh-CN')}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {reports.length === 0 && <div className="text-center py-8 text-gray-500">{t('reports.noReports')}</div>}
      </div>
    </div>
  )
}
