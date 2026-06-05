'use client'

import { useState, useEffect, use } from 'react'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface TaskDetail {
  task: {
    task_id: string
    name: string
    description?: string
    task_type: string
    status: string
    schedule: { schedule_type: string; cron_expression?: string; [key: string]: unknown }
    config: Record<string, unknown>
    retry_policy: { max_retries: number; [key: string]: unknown }
    timeout_policy: { timeout_seconds: number; [key: string]: unknown }
    notification_config: { on_success: boolean; on_failure: boolean; channels: string[]; [key: string]: unknown }
    tags: string[]
    next_run_at?: string
    last_run_at?: string
    workspace_project_id?: string
  }
  recent_runs: Array<{
    run_id: string
    status: string
    triggered_by: string
    started_at: string
    completed_at?: string
    duration_ms?: number
    error_message?: string
    result_summary: Record<string, unknown>
  }>
  logs_summary: { total_runs: number; success: number; failed: number }
  notifications: Array<{
    notification_id: string
    level: string
    title: string
    message: string
    created_at: string
    status: string
  }>
}

const STATUS_BADGES: Record<string, string> = {
  success: 'bg-green-100 text-green-800',
  failed: 'bg-red-100 text-red-800',
  running: 'bg-blue-100 text-blue-800',
  pending: 'bg-gray-100 text-gray-600',
  cancelled: 'bg-yellow-100 text-yellow-800',
  timeout: 'bg-orange-100 text-orange-800',
  skipped: 'bg-gray-100 text-gray-400',
}

export default function TaskDetailPage({ params }: { params: Promise<{ taskId: string }> }) {
  const { taskId } = use(params)
  const [detail, setDetail] = useState<TaskDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')

  useEffect(() => {
    fetchDetail()
  }, [taskId])

  const fetchDetail = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/api/v1/automation/tasks/${taskId}`)
      const data = await res.json()
      setDetail(data)
    } catch (e) {
      console.error('Failed to fetch task detail:', e)
    } finally {
      setLoading(false)
    }
  }

  const runTask = async () => {
    try {
      await fetch(`${API_BASE}/api/v1/automation/tasks/${taskId}/run`, { method: 'POST' })
      fetchDetail()
    } catch (e) {
      console.error('Failed to run task:', e)
    }
  }

  const toggleTask = async () => {
    if (!detail) return
    const endpoint = detail.task.status === 'enabled' ? 'disable' : 'enable'
    try {
      await fetch(`${API_BASE}/api/v1/automation/tasks/${taskId}/${endpoint}`, { method: 'POST' })
      fetchDetail()
    } catch (e) {
      console.error('Failed to toggle task:', e)
    }
  }

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-500">加载中...</div>
  if (!detail) return <div className="flex items-center justify-center h-screen text-gray-500">未找到任务</div>

  const { task, recent_runs, logs_summary, notifications } = detail

  const tabs = [
    { key: 'overview', label: '概览' },
    { key: 'runs', label: `运行历史 (${logs_summary.total_runs})` },
    { key: 'notifications', label: `通知 (${notifications.length})` },
  ]

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-6">
        <a href="/automation" className="text-blue-500 hover:underline text-sm mb-2 inline-block">← 返回 Automation Center</a>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold">{task.name}</h1>
            {task.description && <p className="text-gray-600 mt-2">{task.description}</p>}
          </div>
          <div className="flex items-center space-x-2">
            <span className={`px-3 py-1 rounded text-sm ${task.status === 'enabled' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'}`}>{task.status}</span>
            <button onClick={runTask} className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">Run Now</button>
            <button onClick={toggleTask} className={`px-4 py-2 border rounded-lg ${task.status === 'enabled' ? 'text-red-600 hover:bg-red-50' : 'text-green-600 hover:bg-green-50'}`}>
              {task.status === 'enabled' ? '禁用' : '启用'}
            </button>
          </div>
        </div>
        {task.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-3">
            {task.tags.map(tag => <span key={tag} className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-sm">{tag}</span>)}
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 border-b mb-6">
        {tabs.map(tab => (
          <button key={tab.key} onClick={() => setActiveTab(tab.key)} className={`px-4 py-2 text-sm font-medium ${activeTab === tab.key ? 'border-b-2 border-blue-500 text-blue-600' : 'text-gray-600 hover:text-gray-900'}`}>{tab.label}</button>
        ))}
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">任务配置</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between"><span className="text-gray-500">任务类型</span><span>{task.task_type}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">调度类型</span><span>{String(task.schedule.schedule_type)}</span></div>
              {task.schedule.cron_expression && <div className="flex justify-between"><span className="text-gray-500">Cron</span><span className="font-mono">{String(task.schedule.cron_expression || '')}</span></div>}
              <div className="flex justify-between"><span className="text-gray-500">下次运行</span><span>{task.next_run_at ? new Date(task.next_run_at).toLocaleString('zh-CN') : '-'}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">上次运行</span><span>{task.last_run_at ? new Date(task.last_run_at).toLocaleString('zh-CN') : '-'}</span></div>
            </div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">运行统计</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between"><span className="text-gray-500">总运行次数</span><span>{logs_summary.total_runs}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">成功</span><span className="text-green-600">{logs_summary.success}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">失败</span><span className="text-red-600">{logs_summary.failed}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">最大重试</span><span>{String(task.retry_policy.max_retries)}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">超时时间</span><span>{String(task.timeout_policy.timeout_seconds)}s</span></div>
            </div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">任务配置 (Config)</h3>
            <pre className="text-xs bg-gray-50 p-3 rounded overflow-auto max-h-48">{JSON.stringify(task.config, null, 2)}</pre>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">通知配置</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between"><span className="text-gray-500">成功时通知</span><span>{task.notification_config.on_success ? '是' : '否'}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">失败时通知</span><span>{task.notification_config.on_failure ? '是' : '否'}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">通知渠道</span><span>{Array.isArray(task.notification_config.channels) ? task.notification_config.channels.join(', ') : '-'}</span></div>
            </div>
          </div>
          {task.workspace_project_id && (
            <div className="bg-white rounded-lg shadow p-6 col-span-2">
              <h3 className="font-semibold text-lg mb-2">绑定 Workspace 项目</h3>
              <a href={`/workspace/${task.workspace_project_id}`} className="text-blue-500 hover:underline">{task.workspace_project_id}</a>
            </div>
          )}
        </div>
      )}

      {/* Runs Tab */}
      {activeTab === 'runs' && (
        <div>
          <h3 className="font-semibold text-lg mb-4">运行历史</h3>
          {recent_runs.length === 0 ? (
            <div className="text-center py-8 text-gray-500">暂无运行记录</div>
          ) : (
            <div className="bg-white rounded-lg shadow overflow-hidden">
              <table className="w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="text-left px-4 py-3">Run ID</th>
                    <th className="text-left px-4 py-3">状态</th>
                    <th className="text-left px-4 py-3">触发方式</th>
                    <th className="text-left px-4 py-3">开始时间</th>
                    <th className="text-left px-4 py-3">耗时</th>
                    <th className="text-left px-4 py-3">错误</th>
                  </tr>
                </thead>
                <tbody>
                  {recent_runs.map(run => (
                    <tr key={run.run_id} className="border-t">
                      <td className="px-4 py-3 font-mono text-xs">{run.run_id}</td>
                      <td className="px-4 py-3"><span className={`px-2 py-0.5 rounded text-xs ${STATUS_BADGES[run.status] || ''}`}>{run.status}</span></td>
                      <td className="px-4 py-3">{run.triggered_by}</td>
                      <td className="px-4 py-3">{new Date(run.started_at).toLocaleString('zh-CN')}</td>
                      <td className="px-4 py-3">{run.duration_ms ? `${(run.duration_ms / 1000).toFixed(1)}s` : '-'}</td>
                      <td className="px-4 py-3 text-red-600 text-xs">{run.error_message || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* Notifications Tab */}
      {activeTab === 'notifications' && (
        <div>
          <h3 className="font-semibold text-lg mb-4">通知</h3>
          {notifications.length === 0 ? (
            <div className="text-center py-8 text-gray-500">暂无通知</div>
          ) : (
            <div className="space-y-3">
              {notifications.map(n => (
                <div key={n.notification_id} className={`bg-white rounded-lg shadow p-4 border-l-4 ${n.level === 'error' ? 'border-red-500' : n.level === 'success' ? 'border-green-500' : 'border-blue-500'}`}>
                  <div className="flex items-center justify-between">
                    <h4 className="font-medium">{n.title}</h4>
                    <span className="text-xs text-gray-400">{new Date(n.created_at).toLocaleString('zh-CN')}</span>
                  </div>
                  <p className="text-sm text-gray-600 mt-1">{n.message}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
