'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface Project {
  project_id: string
  title: string
  description?: string
  project_type: string
  status: string
  priority: string
  tags: string[]
  created_at: string
  updated_at: string
}

interface Dashboard {
  summary: {
    n_projects: number
    n_active_projects: number
    n_completed_projects: number
    n_tasks_open: number
    n_reports_linked: number
    n_runs_linked: number
  }
  recent_projects: Project[]
  task_summary: Record<string, number>
}

const STATUS_COLORS: Record<string, string> = {
  active: 'bg-green-100 text-green-800',
  paused: 'bg-yellow-100 text-yellow-800',
  completed: 'bg-blue-100 text-blue-800',
  archived: 'bg-gray-100 text-gray-800',
}

const PRIORITY_COLORS: Record<string, string> = {
  low: 'bg-gray-100 text-gray-600',
  medium: 'bg-blue-100 text-blue-600',
  high: 'bg-orange-100 text-orange-600',
  urgent: 'bg-red-100 text-red-600',
}

export default function WorkspacePage() {
  const { t } = useTranslation()
  const [dashboard, setDashboard] = useState<Dashboard | null>(null)
  const [projects, setProjects] = useState<Project[]>([])
  const [templates, setTemplates] = useState<Array<{ template_id: string; title: string; description: string }>>([])
  const [loading, setLoading] = useState(true)
  const [showCreate, setShowCreate] = useState(false)
  const [showTemplate, setShowTemplate] = useState(false)
  const [filterStatus, setFilterStatus] = useState('')
  const [filterType, setFilterType] = useState('')
  const [filterQuery, setFilterQuery] = useState('')

  // Create form
  const [newTitle, setNewTitle] = useState('')
  const [newDescription, setNewDescription] = useState('')
  const [newType, setNewType] = useState('custom')
  const [newPriority, setNewPriority] = useState('medium')
  const [newTags, setNewTags] = useState('')

  const PROJECT_TYPES: Record<string, string> = {
    asset_research: t('workspace.assetResearch'),
    factor_research: t('workspace.factorResearch'),
    event_study: t('workspace.eventStudy'),
    macro_research: t('workspace.macroResearch'),
    portfolio_research: t('workspace.portfolioResearch'),
    backtest_research: t('workspace.backtestResearch'),
    multi_module_research: t('workspace.multiModuleResearch'),
    custom: t('workspace.custom'),
  }

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    setLoading(true)
    try {
      const [dashRes, projRes, tmplRes] = await Promise.all([
        fetch(`${API_BASE}/api/v1/workspace/dashboard`),
        fetch(`${API_BASE}/api/v1/workspace/projects`),
        fetch(`${API_BASE}/api/v1/workspace/templates`),
      ])
      const dashData = await dashRes.json()
      const projData = await projRes.json()
      const tmplData = await tmplRes.json()
      setDashboard(dashData)
      setProjects(projData.projects || [])
      setTemplates(tmplData.templates || [])
    } catch (e) {
      console.error('Failed to fetch workspace data:', e)
    } finally {
      setLoading(false)
    }
  }

  const createProject = async () => {
    if (!newTitle.trim()) return
    try {
      const res = await fetch(`${API_BASE}/api/v1/workspace/projects`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          title: newTitle,
          description: newDescription || null,
          project_type: newType,
          priority: newPriority,
          tags: newTags.split(',').map(t => t.trim()).filter(Boolean),
        }),
      })
      if (res.ok) {
        setShowCreate(false)
        setNewTitle('')
        setNewDescription('')
        setNewType('custom')
        setNewPriority('medium')
        setNewTags('')
        fetchData()
      }
    } catch (e) {
      console.error('Failed to create project:', e)
    }
  }

  const createFromTemplate = async (templateId: string) => {
    const title = prompt(t('workspace.projectTitlePrompt'))
    if (!title) return
    try {
      const res = await fetch(`${API_BASE}/api/v1/workspace/templates/${templateId}/create`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title }),
      })
      if (res.ok) {
        setShowTemplate(false)
        fetchData()
      }
    } catch (e) {
      console.error('Failed to create from template:', e)
    }
  }

  const filteredProjects = projects.filter(p => {
    if (filterStatus && p.status !== filterStatus) return false
    if (filterType && p.project_type !== filterType) return false
    if (filterQuery) {
      const q = filterQuery.toLowerCase()
      if (!p.title.toLowerCase().includes(q) && !(p.description || '').toLowerCase().includes(q)) return false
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
          <h1 className="text-3xl font-bold">{t('workspace.title')}</h1>
          <p className="text-gray-500 mt-1">{t('workspace.subtitle')}</p>
        </div>
        <div className="flex space-x-3">
          <button onClick={() => setShowTemplate(true)} className="px-4 py-2 border rounded-lg hover:bg-gray-50">
            {t('workspace.createFromTemplate')}
          </button>
          <button onClick={() => setShowCreate(true)} className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">
            {t('workspace.newProject')}
          </button>
        </div>
      </div>

      {/* Dashboard Summary */}
      {dashboard && (
        <div className="grid grid-cols-6 gap-4 mb-8">
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('workspace.totalProjects')}</div>
            <div className="text-2xl font-bold">{dashboard.summary.n_projects}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('workspace.activeProjects')}</div>
            <div className="text-2xl font-bold text-green-600">{dashboard.summary.n_active_projects}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('workspace.completed')}</div>
            <div className="text-2xl font-bold text-blue-600">{dashboard.summary.n_completed_projects}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('workspace.openTasks')}</div>
            <div className="text-2xl font-bold text-orange-600">{dashboard.summary.n_tasks_open}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('workspace.linkedReports')}</div>
            <div className="text-2xl font-bold">{dashboard.summary.n_reports_linked}</div>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <div className="text-sm text-gray-500">{t('workspace.linkedRuns')}</div>
            <div className="text-2xl font-bold">{dashboard.summary.n_runs_linked}</div>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="bg-white rounded-lg shadow p-4 mb-6">
        <div className="flex items-center space-x-4">
          <input
            type="text"
            placeholder={t('workspace.searchProjects')}
            value={filterQuery}
            onChange={e => setFilterQuery(e.target.value)}
            className="flex-1 border rounded px-3 py-2"
          />
          <select value={filterStatus} onChange={e => setFilterStatus(e.target.value)} className="border rounded px-3 py-2">
            <option value="">{t('workspace.allStatus')}</option>
            <option value="active">{t('workspace.active')}</option>
            <option value="paused">{t('workspace.paused')}</option>
            <option value="completed">{t('workspace.completedStatus')}</option>
            <option value="archived">{t('workspace.archived')}</option>
          </select>
          <select value={filterType} onChange={e => setFilterType(e.target.value)} className="border rounded px-3 py-2">
            <option value="">{t('workspace.allTypes')}</option>
            {Object.entries(PROJECT_TYPES).map(([k, v]) => (
              <option key={k} value={k}>{v}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Project List */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredProjects.map(project => (
          <a
            key={project.project_id}
            href={`/workspace/${project.project_id}`}
            className="bg-white rounded-lg shadow p-5 hover:shadow-md transition-shadow block"
          >
            <div className="flex items-start justify-between mb-3">
              <h3 className="font-semibold text-lg flex-1">{project.title}</h3>
              <span className={`px-2 py-0.5 rounded text-xs ${STATUS_COLORS[project.status] || ''}`}>
                {project.status}
              </span>
            </div>
            {project.description && (
              <p className="text-sm text-gray-600 mb-3 line-clamp-2">{project.description}</p>
            )}
            <div className="flex items-center space-x-2 mb-3">
              <span className="text-xs text-gray-500">{PROJECT_TYPES[project.project_type] || project.project_type}</span>
              <span className={`px-2 py-0.5 rounded text-xs ${PRIORITY_COLORS[project.priority] || ''}`}>
                {project.priority}
              </span>
            </div>
            {project.tags.length > 0 && (
              <div className="flex flex-wrap gap-1 mb-3">
                {project.tags.slice(0, 5).map(tag => (
                  <span key={tag} className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-xs">{tag}</span>
                ))}
              </div>
            )}
            <div className="text-xs text-gray-400">
              {t('workspace.created')} {new Date(project.created_at).toLocaleDateString('zh-CN')}
            </div>
          </a>
        ))}
      </div>

      {filteredProjects.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          <p className="text-lg mb-2">{t('workspace.noProjects')}</p>
          <p className="text-sm">{t('workspace.noProjectsDesc')}</p>
        </div>
      )}

      {/* Create Project Modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-lg">
            <h2 className="text-xl font-bold mb-4">{t('workspace.createNewProject')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('workspace.projectTitle')}</label>
                <input type="text" value={newTitle} onChange={e => setNewTitle(e.target.value)} className="w-full border rounded px-3 py-2" placeholder={t('workspace.projectTitlePlaceholder')} />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('workspace.projectDescription')}</label>
                <textarea value={newDescription} onChange={e => setNewDescription(e.target.value)} className="w-full border rounded px-3 py-2" rows={3} placeholder={t('workspace.projectDescriptionPlaceholder')} />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('workspace.projectType')}</label>
                  <select value={newType} onChange={e => setNewType(e.target.value)} className="w-full border rounded px-3 py-2">
                    {Object.entries(PROJECT_TYPES).map(([k, v]) => (
                      <option key={k} value={k}>{v}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('workspace.priority')}</label>
                  <select value={newPriority} onChange={e => setNewPriority(e.target.value)} className="w-full border rounded px-3 py-2">
                    <option value="low">{t('workspace.low')}</option>
                    <option value="medium">{t('workspace.medium')}</option>
                    <option value="high">{t('workspace.high')}</option>
                    <option value="urgent">{t('workspace.urgent')}</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('workspace.tags')}</label>
                <input type="text" value={newTags} onChange={e => setNewTags(e.target.value)} className="w-full border rounded px-3 py-2" placeholder={t('workspace.tagsPlaceholder')} />
              </div>
            </div>
            <div className="flex justify-end space-x-3 mt-6">
              <button onClick={() => setShowCreate(false)} className="px-4 py-2 border rounded-lg hover:bg-gray-50">{t('common.cancel')}</button>
              <button onClick={createProject} className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600">{t('common.create')}</button>
            </div>
          </div>
        </div>
      )}

      {/* Template Selection Modal */}
      {showTemplate && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-2xl max-h-[80vh] overflow-y-auto">
            <h2 className="text-xl font-bold mb-4">{t('workspace.createFromTemplateTitle')}</h2>
            <div className="space-y-3">
              {templates.map(tmpl => (
                <div key={tmpl.template_id} className="border rounded-lg p-4 hover:border-blue-300 cursor-pointer" onClick={() => createFromTemplate(tmpl.template_id)}>
                  <h3 className="font-semibold">{tmpl.title}</h3>
                  <p className="text-sm text-gray-600 mt-1">{tmpl.description}</p>
                </div>
              ))}
            </div>
            <div className="flex justify-end mt-6">
              <button onClick={() => setShowTemplate(false)} className="px-4 py-2 border rounded-lg hover:bg-gray-50">{t('common.close')}</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
