'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface AutomationTask {
  task_id: string
  name: string
  description?: string
  task_type: string
  status: string
  schedule: { schedule_type: string; cron_expression?: string }
  tags: string[]
  next_run_at?: string
  last_run_at?: string
  workspace_project_id?: string
}

interface Dashboard {
  summary: {
    n_tasks: number
    n_enabled_tasks: number
    n_runs_today: number
    n_failed_runs_today: number
    n_running: number
    n_notifications_unread: number
  }
  recent_runs: Array<{ run_id: string; task_id: string; status: string; started_at: string }>
  notifications: Array<{ notification_id: string; level: string; title: string; message: string; created_at: string }>
}

const STATUS_COLORS: Record<string, string> = {
  enabled: 'bg-green-100 text-green-800',
  disabled: 'bg-gray-100 text-gray-600',
  paused: 'bg-yellow-100 text-yellow-800',
  archived: 'bg-gray-100 text-gray-400',
}

export default function AutomationPage() {
  const { t } = useTranslation()
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [tasks, setTasks] = useState<AutomationTask[]>([])
  const [templates, setTemplates] = useState<Array<{ template_id: string; title: string; description: string }>>([])
  const [loading, setLoading] = useState(true)
  const [showCreate, setShowCreate] = useState(false)
  const [showTemplate, setShowTemplate] = useState(false)
  const [filterStatus, setFilterStatus] = useState('')
  const [filterType, setFilterType] = useState('')
  const [filterQuery, setFilterQuery] = useState('')

  // Create form
  const [newName, setNewName] = useState('')
  const [newType, setNewType] = useState('backtest_run')
  const [newCron, setNewCron] = useState('')
  const [newTags, setNewTags] = useState('')

  const TASK_TYPES: Record<string, string> = {
    data_update: t('automation.dataUpdate'),
    data_quality_check: t('automation.dataQualityCheck'),
    asset_analysis: 'Asset Terminal',
    factor_analysis: 'FactorLab',
    event_study: 'EventLab',
    macro_analysis: 'MacroLab',
    portfolio_analysis: 'PortfolioLab',
    backtest_run: 'BacktestLab',
    report_generation: t('automation.reportGeneration'),
    ai_summary: t('automation.aiSummary'),
    workspace_export: t('automation.workspaceExport'),
    research_pipeline: t('automation.researchPipeline'),
  }

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [dashRes, taskRes, tmplRes] = await Promise.all([
        fetch(`${API_BASE}/api/v1/automation/dashboard`),
        fetch(`${API_BASE}/api/v1/automation/tasks`),
        fetch(`${API_BASE}/api/v1/automation/templates`),
      ])
      const dashData = await dashRes.json()
      const taskData = await taskRes.json()
      const tmplData = await tmplRes.json()
      setDashboard(dashData)
      setTasks(taskData.tasks || [])
      setTemplates(tmplData.templates || [])
    } catch (e) {
      console.error('Failed to fetch automation data:', e)
    } finally {
      setLoading(false)
    }
  }

  const createTask = async () => {
    if (!newName.trim()) return
    try {
      const res = await fetch(`${API_BASE}/api/v1/automation/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          name: newName,
          task_type: newType,
          schedule: newCron ? { schedule_type: 'cron', cron_expression: newCron } : { schedule_type: 'manual' },
          tags: newTags.split(',').map(t => t.trim()).filter(Boolean),
        }),
      })
      if (res.ok) {
        setShowCreate(false)
        setNewName('')
        setNewCron('')
        setNewTags('')
        fetchData()
      }
    } catch (e) {
      console.error('Failed to create task:', e)
    }
  }

  const createFromTemplate = async (templateId: string) => {
    const name = prompt(t('automation.taskNamePrompt'))
    if (!name) return
    try {
      const res = await fetch(`${API_BASE}/api/v1/automation/templates/${templateId}/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name }),
      })
      if (res.ok) {
        setShowTemplate(false)
        fetchData()
      }
    } catch (e) {
      console.error('Failed to create from template:', e)
    }
  }

  const runTask = async (taskId: string) => {
    try {
      await fetch(`${API_BASE}/api/v1/automation/tasks/${taskId}/run`, { method: 'POST' })
      fetchData()
    } catch (e) {
      console.error('Failed to run task:', e)
    }
  }

  const toggleTask = async (taskId: string, currentStatus: string) => {
    const endpoint = currentStatus === 'enabled' ? 'disable' : 'enable'
    try {
      await fetch(`${API_BASE}/api/v1/automation/tasks/${taskId}/${endpoint}`, { method: 'POST' })
      fetchData()
    } catch (e) {
      console.error('Failed to toggle task:', e)
    }
  }

  const filteredTasks = tasks.filter(t => {
    if (filterStatus && t.status !== filterStatus) return false
    if (filterType && t.task_type !== filterType) return false
    if (filterQuery) {
      const q = filterQuery.toLowerCase()
      if (!t.name.toLowerCase().includes(q) && !(t.description || '').toLowerCase().includes(q)) return false
    }
    return true
  })

  if (loading) {
    return <div className="flex items-center justify-center h-screen text-gray-500">{t('common.loading')}</div>
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-3xl font-bold">{t('automation.title')}</h1>
          <p className="text-gray-500 mt-1">{t('automation.subtitle')}</p>
        </div>
        <div className="flex space-x-3">
          <button onClick={() => setShowTemplate(true)} className="px-4 py-2 border rounded-lg hover:bg-gray-50">{t('automation.createFromTemplate')}</button>
          <button onClick={() => setShowCreate(true)} className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">{t('automation.newTask')}</button>
        </div>
      </div>

      {/* Dashboard Summary */}
      {dashboard && (
        <div className="grid grid-cols-6 gap-4 mb-8">
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('automation.totalTasks')}</div>
            <div className="text-2xl font-bold">{dashboard.summary.n_tasks}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('automation.enabledTasks')}</div>
            <div className="text-2xl font-bold text-green-600">{dashboard.summary.n_enabled_tasks}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('automation.todayRuns')}</div>
            <div className="text-2xl font-bold">{dashboard.summary.n_runs_today}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('automation.todayFailed')}</div>
            <div className="text-2xl font-bold text-red-600">{dashboard.summary.n_failed_runs_today}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('automation.running')}</div>
            <div className="text-2xl font-bold text-blue-600">{dashboard.summary.n_running}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('automation.unreadNotifications')}</div>
            <div className="text-2xl font-bold text-orange-600">{dashboard.summary.n_notifications_unread}</div>
          </div>
        </div>
      )}

      {/* Recent Notifications */}
      {dashboard && dashboard.notifications.length > 0 && (
        <div className="bg-white rounded-lg shadow p-4 mb-6">
          <h3 className="font-semibold mb-3">{t('automation.recentNotifications')}</h3>
          <div className="space-y-2">
            {dashboard.notifications.map(n => (
              <div key={n.notification_id} className={`p-2 rounded text-sm ${n.level === 'error' ? 'bg-red-50 text-red-700' : 'bg-blue-50 text-blue-700'}`}>
                {n.title}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <div className="flex items-center space-x-4">
          <input type="text" placeholder={t('automation.searchTasks')} value={filterQuery} onChange={e => setFilterQuery(e.target.value)} className="flex-1 border rounded px-3 py-2" />
          <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)} className="border rounded px-3 py-2">
            <option value="">{t('automation.allStatus')}</option>
            <option value="enabled">{t('common.enabled')}</option>
            <option value="disabled">{t('common.disabled')}</option>
          </select>
          <select value={filterType} onChange={e => setFilterType(e.target.value)} className="border rounded px-3 py-2">
            <option value="">{t('automation.allTypes')}</option>
            {Object.entries(TASK_TYPES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </div>
      </div>

      {/* Task List */}
      <div className="space-y-3">
        {filteredTasks.map(task => (
          <div key={task.task_id} className="bg-white rounded-lg shadow p-4">
            <div className="flex items-center justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-3">
                  <a href={`/automation/${task.task_id}`} className="font-semibold hover:text-blue-600">{task.name}</a>
                  <span className={`px-2 py-0.5 rounded text-xs ${STATUS_COLORS[task.status] || ''}`}>{task.status}</span>
                  <span className="text-xs text-gray-500">{TASK_TYPES[task.task_type] || task.task_type}</span>
                </div>
                {task.description && <p className="text-sm text-gray-600 mt-1">{task.description}</p>}
                <div className="flex items-center space-x-4 mt-2 text-xs text-gray-500">
                  {task.schedule.schedule_type === 'cron' && <span>{t('automation.cron')} {task.schedule.cron_expression}</span>}
                  {task.schedule.schedule_type === 'interval' && <span>{t('automation.interval')}</span>}
                  {task.schedule.schedule_type === 'manual' && <span>{t('automation.manualTrigger')}</span>}
                  {task.next_run_at && <span>{t('automation.nextRun')} {new Date(task.next_run_at).toLocaleString('zh-CN')}</span>}
                  {task.last_run_at && <span>{t('automation.lastRun')} {new Date(task.last_run_at).toLocaleString('zh-CN')}</span>}
                </div>
                {task.tags.length > 0 && (
                  <div className="flex flex-wrap gap-1 mt-2">
                    {task.tags.map(tag => <span key={tag} className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-xs">{tag}</span>)}
                  </div>
                )}
              </div>
              <div className="flex items-center space-x-2 ml-4">
                <button onClick={() => runTask(task.task_id)} className="px-3 py-1 bg-blue-500 text-white rounded text-sm hover:bg-blue-600">{t('automation.runNow')}</button>
                <button onClick={() => toggleTask(task.task_id, task.status)} className={`px-3 py-1 border rounded text-sm ${task.status === 'enabled' ? 'text-red-600 hover:bg-red-50' : 'text-green-600 hover:bg-green-50'}`}>
                  {task.status === 'enabled' ? t('common.disabled') : t('common.enabled')}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {filteredTasks.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          <p className="text-lg mb-2">{t('automation.noTasks')}</p>
          <p className="text-sm">{t('automation.noTasksDesc')}</p>
        </div>
      )}

      {/* Create Task Modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-lg">
            <h2 className="text-xl font-bold mb-4">{t('automation.createNewTask')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('automation.taskName')}</label>
                <input type="text" value={newName} onChange={e => setNewName(e.target.value)} className="w-full border rounded px-3 py-2" placeholder={t('automation.taskNamePlaceholder')} />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('automation.taskType')}</label>
                <select value={newType} onChange={e => setNewType(e.target.value)} className="w-full border rounded px-3 py-2">
                  {Object.entries(TASK_TYPES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('automation.cronExpression')}</label>
                <input type="text" value={newCron} onChange={e => setNewCron(e.target.value)} className="w-full border rounded px-3 py-2" placeholder={t('automation.cronPlaceholder')} />
                <p className="text-xs text-gray-500 mt-1">{t('automation.cronExample')}</p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('automation.tags')}</label>
                <input type="text" value={newTags} onChange={e => setNewTags(e.target.value)} className="w-full border rounded px-3 py-2" placeholder={t('automation.tagsPlaceholder')} />
              </div>
            </div>
            <div className="flex justify-end space-x-3 mt-6">
              <button onClick={() => setShowCreate(false)} className="px-4 py-2 border rounded-lg">{t('common.cancel')}</button>
              <button onClick={createTask} className="px-4 py-2 bg-blue-500 text-white rounded-lg">{t('common.create')}</button>
            </div>
          </div>
        </div>
      )}

      {/* Template Selection Modal */}
      {showTemplate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-2xl max-h-[80vh] overflow-y-auto">
            <h2 className="text-xl font-bold mb-4">{t('automation.createFromTemplateTitle')}</h2>
            <div className="space-y-3">
              {templates.map(tmpl => (
                <div key={tmpl.template_id} className="border rounded-lg p-4 hover:border-blue-300 cursor-pointer" onClick={() => createFromTemplate(tmpl.template_id)}>
                  <h3 className="font-semibold">{tmpl.title}</h3>
                  <p className="text-sm text-gray-600 mt-1">{tmpl.description}</p>
                </div>
              ))}
            </div>
            <div className="flex justify-end mt-6">
              <button onClick={() => setShowTemplate(false)} className="px-4 py-2 border rounded-lg">{t('common.close')}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
