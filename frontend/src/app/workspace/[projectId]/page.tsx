'use client'

import { useState, useEffect, use } from 'react'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface ProjectDetail {
  project: {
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
  items: Array<{
    item_id: string
    item_type: string
    title: string
    source_module?: string
    source_run_id?: string
    tags: string[]
    pinned: boolean
    resolved_summary?: Record<string, unknown>
  }>
  notes: Array<{
    note_id: string
    title: string
    content_markdown: string
    tags: string[]
    created_at: string
  }>
  tasks: Array<{
    task_id: string
    title: string
    description?: string
    status: string
    priority: string
    due_date?: string
    created_at: string
    completed_at?: string
  }>
  hypotheses: Array<{
    hypothesis_id: string
    statement: string
    rationale?: string
    status: string
    confidence?: number
    evidence_item_ids: string[]
  }>
  datasets: Array<{
    dataset_id: string
    name: string
    data_source: string
    data_type: string
    start_date?: string
    end_date?: string
  }>
  timeline: Array<{
    event_id: string
    event_type: string
    title: string
    created_at: string
  }>
  summary: {
    n_items: number
    n_notes: number
    n_tasks: number
    n_tasks_done: number
    n_hypotheses: number
    n_datasets: number
    progress: number
  }
}

const TABS = [
  { key: 'overview', label: '概览' },
  { key: 'runs', label: '分析运行' },
  { key: 'notes', label: '笔记' },
  { key: 'tasks', label: '任务' },
  { key: 'hypotheses', label: '假设' },
  { key: 'datasets', label: '数据集' },
  { key: 'ai', label: 'AI 上下文' },
  { key: 'timeline', label: '时间线' },
  { key: 'export', label: '导出' },
]

export default function ProjectDetailPage({ params }: { params: Promise<{ projectId: string }> }) {
  const { projectId } = use(params)
  const [detail, setDetail] = useState<ProjectDetail | null>(null)
  const [loading, setLoading] = useState(true)
  const [activeTab, setActiveTab] = useState('overview')

  // Note form
  const [showNoteForm, setShowNoteForm] = useState(false)
  const [noteTitle, setNoteTitle] = useState('')
  const [noteContent, setNoteContent] = useState('')

  // Task form
  const [showTaskForm, setShowTaskForm] = useState(false)
  const [taskTitle, setTaskTitle] = useState('')
  const [taskPriority, setTaskPriority] = useState('medium')

  // Hypothesis form
  const [showHypForm, setShowHypForm] = useState(false)
  const [hypStatement, setHypStatement] = useState('')
  const [hypRationale, setHypRationale] = useState('')

  // Item form
  const [showItemForm, setShowItemForm] = useState(false)
  const [itemType, setItemType] = useState('backtest_run')
  const [itemTitle, setItemTitle] = useState('')
  const [itemRunId, setItemRunId] = useState('')
  const [itemModule, setItemModule] = useState('')

  // Export
  const [exportContent, setExportContent] = useState('')

  // AI context
  const [aiContext, setAiContext] = useState<Record<string, unknown> | null>(null)
  const [memoContent, setMemoContent] = useState('')

  useEffect(() => {
    fetchDetail()
  }, [projectId])

  const fetchDetail = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}`)
      if (!res.ok) {
        setDetail(null)
        return
      }
      const data = await res.json()
      setDetail(data)
    } catch (e) {
      console.error('Failed to fetch project:', e)
      setDetail(null)
    } finally {
      setLoading(false)
    }
  }

  const addNote = async () => {
    if (!noteTitle.trim()) return
    try {
      await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}/notes`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: noteTitle, content_markdown: noteContent }),
      })
      setShowNoteForm(false)
      setNoteTitle('')
      setNoteContent('')
      fetchDetail()
    } catch (e) {
      console.error('Failed to add note:', e)
    }
  }

  const addTask = async () => {
    if (!taskTitle.trim()) return
    try {
      await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}/tasks`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ title: taskTitle, priority: taskPriority }),
      })
      setShowTaskForm(false)
      setTaskTitle('')
      fetchDetail()
    } catch (e) {
      console.error('Failed to add task:', e)
    }
  }

  const completeTask = async (taskId: string) => {
    try {
      await fetch(`${API_BASE}/api/v1/workspace/tasks/${taskId}/complete`, { method: 'POST' })
      fetchDetail()
    } catch (e) {
      console.error('Failed to complete task:', e)
    }
  }

  const addHypothesis = async () => {
    if (!hypStatement.trim()) return
    try {
      await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}/hypotheses`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ statement: hypStatement, rationale: hypRationale }),
      })
      setShowHypForm(false)
      setHypStatement('')
      setHypRationale('')
      fetchDetail()
    } catch (e) {
      console.error('Failed to add hypothesis:', e)
    }
  }

  const addItem = async () => {
    if (!itemTitle.trim()) return
    try {
      await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}/items`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          item_type: itemType,
          title: itemTitle,
          source_run_id: itemRunId || null,
          source_module: itemModule || null,
        }),
      })
      setShowItemForm(false)
      setItemTitle('')
      setItemRunId('')
      setItemModule('')
      fetchDetail()
    } catch (e) {
      console.error('Failed to add item:', e)
    }
  }

  const exportProject = async (format: string) => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}/export`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ format }),
      })
      const data = await res.json()
      setExportContent(data.content || '')
    } catch (e) {
      console.error('Failed to export:', e)
    }
  }

  const fetchAIContext = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}/ai-context`)
      const data = await res.json()
      setAiContext(data)
    } catch (e) {
      console.error('Failed to fetch AI context:', e)
    }
  }

  const generateMemo = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/workspace/projects/${projectId}/research-memo`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ provider: 'mock' }),
      })
      const data = await res.json()
      setMemoContent(data.content || '')
    } catch (e) {
      console.error('Failed to generate memo:', e)
    }
  }

  if (loading) {
    return <div className="flex items-center justify-center h-screen text-gray-500">加载中...</div>
  }

  if (!detail) {
    return <div className="flex items-center justify-center h-screen text-gray-500">未找到项目</div>
  }

  const { project, items, notes, tasks, hypotheses, datasets, timeline, summary } = detail

  return (
    <div className="container mx-auto px-4 py-8">
      {/* Header */}
      <div className="mb-6">
        <div className="flex items-center justify-between">
          <div>
            <a href="/workspace" className="text-blue-500 hover:underline text-sm mb-2 inline-block">← 返回 Workspace</a>
            <h1 className="text-3xl font-bold">{project.title}</h1>
            {project.description && <p className="text-gray-600 mt-2">{project.description}</p>}
          </div>
          <div className="flex space-x-2">
            <span className={`px-3 py-1 rounded text-sm ${project.status === 'active' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-600'}`}>
              {project.status}
            </span>
            <span className={`px-3 py-1 rounded text-sm ${project.priority === 'high' ? 'bg-orange-100 text-orange-600' : 'bg-gray-100 text-gray-600'}`}>
              {project.priority}
            </span>
          </div>
        </div>
        {project.tags.length > 0 && (
          <div className="flex flex-wrap gap-2 mt-3">
            {project.tags.map(tag => (
              <span key={tag} className="px-2 py-0.5 bg-gray-100 text-gray-600 rounded text-sm">{tag}</span>
            ))}
          </div>
        )}
        {/* Progress bar */}
        <div className="mt-4">
          <div className="flex items-center justify-between text-sm text-gray-500 mb-1">
            <span>项目进度</span>
            <span>{summary.n_tasks_done}/{summary.n_tasks} 任务完成</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div className="bg-blue-500 h-2 rounded-full" style={{ width: `${summary.progress * 100}%` }}></div>
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 border-b mb-6">
        {TABS.map(tab => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 text-sm font-medium transition-colors ${
              activeTab === tab.key
                ? 'border-b-2 border-blue-500 text-blue-600'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">项目摘要</h3>
            <div className="space-y-2 text-sm">
              <div className="flex justify-between"><span className="text-gray-500">类型</span><span>{project.project_type}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">绑定运行</span><span>{items.filter(i => i.item_type.endsWith('_run')).length}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">绑定报告</span><span>{items.filter(i => i.item_type === 'report').length}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">笔记</span><span>{summary.n_notes}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">任务</span><span>{summary.n_tasks}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">假设</span><span>{summary.n_hypotheses}</span></div>
              <div className="flex justify-between"><span className="text-gray-500">数据集</span><span>{summary.n_datasets}</span></div>
            </div>
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">待办任务</h3>
            {tasks.filter(t => t.status === 'todo').slice(0, 5).map(t => (
              <div key={t.task_id} className="flex items-center justify-between py-2 border-b last:border-0">
                <span className="text-sm">{t.title}</span>
                <span className={`text-xs px-2 py-0.5 rounded ${t.priority === 'high' ? 'bg-orange-100 text-orange-600' : 'bg-gray-100 text-gray-500'}`}>{t.priority}</span>
              </div>
            ))}
            {tasks.filter(t => t.status === 'todo').length === 0 && <p className="text-sm text-gray-500">暂无待办任务</p>}
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">研究假设</h3>
            {hypotheses.slice(0, 3).map(h => (
              <div key={h.hypothesis_id} className="py-2 border-b last:border-0">
                <p className="text-sm">{h.statement}</p>
                <span className={`text-xs px-2 py-0.5 rounded mt-1 inline-block ${h.status === 'supported' ? 'bg-green-100 text-green-600' : h.status === 'rejected' ? 'bg-red-100 text-red-600' : 'bg-gray-100 text-gray-500'}`}>{h.status}</span>
              </div>
            ))}
            {hypotheses.length === 0 && <p className="text-sm text-gray-500">暂无研究假设</p>}
          </div>
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="font-semibold text-lg mb-4">最近活动</h3>
            {timeline.slice(0, 5).map(e => (
              <div key={e.event_id} className="py-2 border-b last:border-0">
                <p className="text-sm">{e.title}</p>
                <p className="text-xs text-gray-400">{new Date(e.created_at).toLocaleString('zh-CN')}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Runs Tab */}
      {activeTab === 'runs' && (
        <div>
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-semibold text-lg">已绑定分析运行</h3>
            <button onClick={() => setShowItemForm(true)} className="px-3 py-1 bg-blue-500 text-white rounded text-sm">+ 添加运行</button>
          </div>
          {items.filter(i => i.item_type.endsWith('_run')).length === 0 ? (
            <div className="text-center py-8 text-gray-500">暂未绑定分析运行</div>
          ) : (
            <div className="space-y-3">
              {items.filter(i => i.item_type.endsWith('_run')).map(item => (
                <div key={item.item_id} className="bg-white rounded-lg shadow p-4">
                  <div className="flex items-start justify-between">
                    <div>
                      <h4 className="font-medium">{item.title}</h4>
                      <p className="text-sm text-gray-500">模块: {item.source_module || '-'} | Run ID: {item.source_run_id || '-'}</p>
                    </div>
                    {item.pinned && <span className="text-yellow-500">📌</span>}
                  </div>
                  {item.resolved_summary && item.resolved_summary.status === 'ok' && (
                    <div className="mt-2 grid grid-cols-4 gap-2 text-xs">
                      {Object.entries(item.resolved_summary).filter(([k]) => !['status', 'warnings'].includes(k)).map(([k, v]) => (
                        <div key={k}><span className="text-gray-500">{k}:</span> {typeof v === 'number' ? (v as number).toFixed(4) : String(v)}</div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Notes Tab */}
      {activeTab === 'notes' && (
        <div>
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-semibold text-lg">研究笔记</h3>
            <button onClick={() => setShowNoteForm(true)} className="px-3 py-1 bg-blue-500 text-white rounded text-sm">+ 新建笔记</button>
          </div>
          {notes.length === 0 ? (
            <div className="text-center py-8 text-gray-500">暂无笔记</div>
          ) : (
            <div className="space-y-4">
              {notes.map(note => (
                <div key={note.note_id} className="bg-white rounded-lg shadow p-4">
                  <h4 className="font-medium mb-2">{note.title}</h4>
                  <div className="text-sm text-gray-700 whitespace-pre-wrap max-h-40 overflow-y-auto">{note.content_markdown}</div>
                  <p className="text-xs text-gray-400 mt-2">{new Date(note.created_at).toLocaleString('zh-CN')}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Tasks Tab */}
      {activeTab === 'tasks' && (
        <div>
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-semibold text-lg">任务清单</h3>
            <button onClick={() => setShowTaskForm(true)} className="px-3 py-1 bg-blue-500 text-white rounded text-sm">+ 新建任务</button>
          </div>
          {['todo', 'doing', 'done', 'blocked'].map(status => {
            const statusTasks = tasks.filter(t => t.status === status)
            if (statusTasks.length === 0) return null
            const statusLabel: Record<string, string> = { todo: '待办', doing: '进行中', done: '已完成', blocked: '阻塞' }
            return (
              <div key={status} className="mb-6">
                <h4 className="font-medium text-gray-700 mb-2">{statusLabel[status]} ({statusTasks.length})</h4>
                <div className="space-y-2">
                  {statusTasks.map(task => (
                    <div key={task.task_id} className="bg-white rounded-lg shadow p-3 flex items-center justify-between">
                      <div>
                        <span className="text-sm">{task.title}</span>
                        <span className={`ml-2 text-xs px-2 py-0.5 rounded ${task.priority === 'high' ? 'bg-orange-100 text-orange-600' : 'bg-gray-100 text-gray-500'}`}>{task.priority}</span>
                      </div>
                      {task.status !== 'done' && (
                        <button onClick={() => completeTask(task.task_id)} className="text-xs text-green-600 hover:underline">完成</button>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )
          })}
        </div>
      )}

      {/* Hypotheses Tab */}
      {activeTab === 'hypotheses' && (
        <div>
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-semibold text-lg">研究假设</h3>
            <button onClick={() => setShowHypForm(true)} className="px-3 py-1 bg-blue-500 text-white rounded text-sm">+ 新建假设</button>
          </div>
          <p className="text-xs text-gray-500 mb-4">假设状态仅代表当前样本和模型下的阶段性判断，不构成投资建议。</p>
          {hypotheses.length === 0 ? (
            <div className="text-center py-8 text-gray-500">暂无研究假设</div>
          ) : (
            <div className="space-y-3">
              {hypotheses.map(h => (
                <div key={h.hypothesis_id} className="bg-white rounded-lg shadow p-4">
                  <p className="font-medium">{h.statement}</p>
                  {h.rationale && <p className="text-sm text-gray-600 mt-1">依据: {h.rationale}</p>}
                  <div className="flex items-center space-x-3 mt-2">
                    <span className={`text-xs px-2 py-0.5 rounded ${h.status === 'supported' ? 'bg-green-100 text-green-600' : h.status === 'rejected' ? 'bg-red-100 text-red-600' : 'bg-gray-100 text-gray-500'}`}>{h.status}</span>
                    {h.confidence != null && <span className="text-xs text-gray-500">置信度: {(h.confidence * 100).toFixed(0)}%</span>}
                    {h.evidence_item_ids.length > 0 && <span className="text-xs text-gray-500">证据: {h.evidence_item_ids.length} 项</span>}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Datasets Tab */}
      {activeTab === 'datasets' && (
        <div>
          <h3 className="font-semibold text-lg mb-4">数据集引用</h3>
          {datasets.length === 0 ? (
            <div className="text-center py-8 text-gray-500">暂无数据集引用</div>
          ) : (
            <div className="space-y-3">
              {datasets.map(ds => (
                <div key={ds.dataset_id} className="bg-white rounded-lg shadow p-4">
                  <h4 className="font-medium">{ds.name}</h4>
                  <p className="text-sm text-gray-600">来源: {ds.data_source} | 类型: {ds.data_type}</p>
                  {ds.start_date && <p className="text-sm text-gray-500">区间: {ds.start_date} ~ {ds.end_date || '-'}</p>}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* AI Context Tab */}
      {activeTab === 'ai' && (
        <div>
          <div className="flex justify-between items-center mb-4">
            <h3 className="font-semibold text-lg">AI 上下文</h3>
            <div className="flex space-x-2">
              <button onClick={fetchAIContext} className="px-3 py-1 border rounded text-sm">读取项目上下文</button>
              <button onClick={generateMemo} className="px-3 py-1 bg-blue-500 text-white rounded text-sm">生成研究备忘录</button>
            </div>
          </div>
          {aiContext && (
            <div className="bg-white rounded-lg shadow p-4 mb-4">
              <pre className="text-sm whitespace-pre-wrap">{String(aiContext.context_summary || '')}</pre>
            </div>
          )}
          {memoContent && (
            <div className="bg-white rounded-lg shadow p-4">
              <h4 className="font-medium mb-2">研究备忘录</h4>
              <div className="text-sm whitespace-pre-wrap max-h-96 overflow-y-auto">{memoContent}</div>
            </div>
          )}
        </div>
      )}

      {/* Timeline Tab */}
      {activeTab === 'timeline' && (
        <div>
          <h3 className="font-semibold text-lg mb-4">项目时间线</h3>
          {timeline.length === 0 ? (
            <div className="text-center py-8 text-gray-500">暂无活动记录</div>
          ) : (
            <div className="space-y-3">
              {timeline.map(e => (
                <div key={e.event_id} className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-blue-500 rounded-full mt-2"></div>
                  <div>
                    <p className="text-sm">{e.title}</p>
                    <p className="text-xs text-gray-400">{new Date(e.created_at).toLocaleString('zh-CN')}</p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Export Tab */}
      {activeTab === 'export' && (
        <div>
          <h3 className="font-semibold text-lg mb-4">导出项目</h3>
          <div className="flex space-x-3 mb-4">
            <button onClick={() => exportProject('markdown')} className="px-4 py-2 bg-blue-500 text-white rounded-lg">导出 Markdown</button>
            <button onClick={() => exportProject('html')} className="px-4 py-2 border rounded-lg">导出 HTML</button>
          </div>
          {exportContent && (
            <div className="bg-white rounded-lg shadow p-4">
              <pre className="text-sm whitespace-pre-wrap max-h-96 overflow-y-auto">{exportContent}</pre>
            </div>
          )}
        </div>
      )}

      {/* Add Item Modal */}
      {showItemForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <h3 className="font-semibold mb-4">添加分析运行</h3>
            <div className="space-y-3">
              <div>
                <label className="block text-sm mb-1">类型</label>
                <select value={itemType} onChange={e => setItemType(e.target.value)} className="w-full border rounded px-3 py-2">
                  <option value="backtest_run">Backtest Run</option>
                  <option value="macro_run">Macro Run</option>
                  <option value="portfolio_run">Portfolio Run</option>
                  <option value="factor_run">Factor Run</option>
                  <option value="event_run">Event Run</option>
                  <option value="asset_run">Asset Run</option>
                  <option value="report">Report</option>
                </select>
              </div>
              <div>
                <label className="block text-sm mb-1">标题</label>
                <input type="text" value={itemTitle} onChange={e => setItemTitle(e.target.value)} className="w-full border rounded px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm mb-1">Run ID</label>
                <input type="text" value={itemRunId} onChange={e => setItemRunId(e.target.value)} className="w-full border rounded px-3 py-2" placeholder="backtest_run_xxx" />
              </div>
              <div>
                <label className="block text-sm mb-1">模块</label>
                <input type="text" value={itemModule} onChange={e => setItemModule(e.target.value)} className="w-full border rounded px-3 py-2" placeholder="backtestlab" />
              </div>
            </div>
            <div className="flex justify-end space-x-2 mt-4">
              <button onClick={() => setShowItemForm(false)} className="px-4 py-2 border rounded">取消</button>
              <button onClick={addItem} className="px-4 py-2 bg-blue-500 text-white rounded">添加</button>
            </div>
          </div>
        </div>
      )}

      {/* Add Note Modal */}
      {showNoteForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-lg">
            <h3 className="font-semibold mb-4">新建笔记</h3>
            <div className="space-y-3">
              <input type="text" value={noteTitle} onChange={e => setNoteTitle(e.target.value)} className="w-full border rounded px-3 py-2" placeholder="笔记标题" />
              <textarea value={noteContent} onChange={e => setNoteContent(e.target.value)} className="w-full border rounded px-3 py-2" rows={8} placeholder="Markdown 内容..." />
            </div>
            <div className="flex justify-end space-x-2 mt-4">
              <button onClick={() => setShowNoteForm(false)} className="px-4 py-2 border rounded">取消</button>
              <button onClick={addNote} className="px-4 py-2 bg-blue-500 text-white rounded">创建</button>
            </div>
          </div>
        </div>
      )}

      {/* Add Task Modal */}
      {showTaskForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-md">
            <h3 className="font-semibold mb-4">新建任务</h3>
            <div className="space-y-3">
              <input type="text" value={taskTitle} onChange={e => setTaskTitle(e.target.value)} className="w-full border rounded px-3 py-2" placeholder="任务标题" />
              <select value={taskPriority} onChange={e => setTaskPriority(e.target.value)} className="w-full border rounded px-3 py-2">
                <option value="low">低优先级</option>
                <option value="medium">中优先级</option>
                <option value="high">高优先级</option>
                <option value="urgent">紧急</option>
              </select>
            </div>
            <div className="flex justify-end space-x-2 mt-4">
              <button onClick={() => setShowTaskForm(false)} className="px-4 py-2 border rounded">取消</button>
              <button onClick={addTask} className="px-4 py-2 bg-blue-500 text-white rounded">创建</button>
            </div>
          </div>
        </div>
      )}

      {/* Add Hypothesis Modal */}
      {showHypForm && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 w-full max-w-lg">
            <h3 className="font-semibold mb-4">新建研究假设</h3>
            <div className="space-y-3">
              <textarea value={hypStatement} onChange={e => setHypStatement(e.target.value)} className="w-full border rounded px-3 py-2" rows={3} placeholder="假设陈述..." />
              <textarea value={hypRationale} onChange={e => setHypRationale(e.target.value)} className="w-full border rounded px-3 py-2" rows={3} placeholder="理论依据..." />
            </div>
            <div className="flex justify-end space-x-2 mt-4">
              <button onClick={() => setShowHypForm(false)} className="px-4 py-2 border rounded">取消</button>
              <button onClick={addHypothesis} className="px-4 py-2 bg-blue-500 text-white rounded">创建</button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
