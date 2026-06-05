'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface IndicatorInfo {
  indicator_code: string
  indicator_name: string
  category: string
  frequency: string
  unit?: string
  direction: string
  description?: string
}

interface MacroResult {
  run_id: string
  status: string
  summary: Record<string, unknown>
  indicator_series: Array<Record<string, unknown>>
  category_scores: Array<Record<string, unknown>>
  macro_score_series: Array<Record<string, unknown>>
  regime_series: Array<Record<string, unknown>>
  asset_returns: Array<Record<string, unknown>>
  macro_asset_correlations: Array<Record<string, unknown>>
  asset_performance_by_regime: Array<Record<string, unknown>>
  rotation_signals: Array<Record<string, unknown>>
  quality_warnings: string[]
  report_available: boolean
}

export default function MacroLabPage() {
  const { t } = useTranslation()
  const [activeTab, setActiveTab] = useState('config')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<MacroResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [indicators, setIndicators] = useState<IndicatorInfo[]>([])
  const [report, setReport] = useState<string | null>(null)

  // Config
  const [macroSource, setMacroSource] = useState('sample')
  const [assetSource, setAssetSource] = useState('sample')
  const [startDate, setStartDate] = useState('2016-01-01')
  const [endDate, setEndDate] = useState('2025-12-31')
  const [frequency, setFrequency] = useState('monthly')
  const [regimeMethod, setRegimeMethod] = useState('growth_inflation')
  const [selectedIndicators, setSelectedIndicators] = useState<string[]>([])
  const [includeRotation, setIncludeRotation] = useState(true)

  useEffect(() => {
    fetchIndicators()
  }, [])

  const fetchIndicators = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/macro/indicators`)
      const data = await res.json()
      setIndicators(data.indicators || [])
    } catch (e) {
      console.error('Failed to fetch indicators:', e)
    }
  }

  const runAnalysis = async () => {
    setLoading(true)
    setError(null)
    setResult(null)
    setReport(null)

    try {
      const res = await fetch(`${API_BASE}/api/v1/macro/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          macro_source: macroSource,
          asset_source: assetSource,
          start_date: startDate,
          end_date: endDate,
          frequency,
          regime_method: regimeMethod,
          indicators: selectedIndicators.length > 0 ? selectedIndicators : undefined,
          include_rotation_signal: includeRotation,
        }),
      })

      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Analysis failed')
      }

      const data = await res.json()
      setResult(data)
      setActiveTab('overview')
    } catch (e: unknown) {
      setError((e as Error).message)
    } finally {
      setLoading(false)
    }
  }

  const generateReport = async () => {
    if (!result) return
    try {
      const res = await fetch(`${API_BASE}/api/v1/macro/runs/${result.run_id}/report`, { method: 'POST' })
      const data = await res.json()
      setReport(data.content)
      setActiveTab('report')
    } catch (e) {
      alert('报告生成失败')
    }
  }

  const fmtNum = (val: unknown, decimals = 4) => {
    if (val == null || typeof val !== 'number') return 'N/A'
    return val.toFixed(decimals)
  }

  const fmtPct = (val: unknown) => {
    if (val == null || typeof val !== 'number') return 'N/A'
    return (val * 100).toFixed(2) + '%'
  }

  const tabs = [
    { key: 'config', label: t('macrolab.config') },
    { key: 'overview', label: t('macrolab.overview'), disabled: !result },
    { key: 'indicators', label: t('macrolab.indicators'), disabled: !result },
    { key: 'regime', label: t('macrolab.regime'), disabled: !result },
    { key: 'rotation', label: t('macrolab.rotation'), disabled: !result },
    { key: 'score', label: t('macrolab.score'), disabled: !result },
    { key: 'report', label: t('macrolab.report'), disabled: !result },
  ]

  const indicatorCategories = Array.from(new Set(indicators.map(i => i.category)))

  return (
    <div className="container mx-auto py-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t('macrolab.title')}</h1>
        <p className="text-gray-500 mt-1">{t('macrolab.subtitle')}</p>
      </div>

      {/* Tabs */}
      <div className="flex space-x-1 border-b">
        {tabs.map(tab => (
          <button
            key={tab.key}
            onClick={() => !tab.disabled && setActiveTab(tab.key)}
            className={`px-4 py-2 text-sm font-medium transition-colors ${
              activeTab === tab.key
                ? 'border-b-2 border-blue-500 text-blue-600'
                : tab.disabled
                ? 'text-gray-400 cursor-not-allowed'
                : 'text-gray-600 hover:text-gray-900'
            }`}
            disabled={tab.disabled}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Config Tab */}
      {activeTab === 'config' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6 space-y-4">
            <h2 className="text-xl font-semibold">{t('macrolab.dateRange')}</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('macrolab.startDate')}</label>
                <input type="date" value={startDate} onChange={e => setStartDate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('macrolab.endDate')}</label>
                <input type="date" value={endDate} onChange={e => setEndDate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
              </div>
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">频率</label>
                <select value={frequency} onChange={e => setFrequency(e.target.value)} className="w-full border rounded-md px-3 py-2">
                  <option value="daily">日频</option>
                  <option value="weekly">周频</option>
                  <option value="monthly">月频</option>
                  <option value="quarterly">季频</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('macrolab.regimeModel')}</label>
                <select value={regimeMethod} onChange={e => setRegimeMethod(e.target.value)} className="w-full border rounded-md px-3 py-2">
                  <option value="growth_inrowth_inflation">增长-通胀</option>
                  <option value="growth_inflation">增长-通胀</option>
                  <option value="credit_liquidity">信用-流动性</option>
                </select>
              </div>
            </div>
            <label className="flex items-center">
              <input type="checkbox" checked={includeRotation} onChange={e => setIncludeRotation(e.target.checked)} className="mr-2" />
              <span className="text-sm text-gray-700">包含轮动信号</span>
            </label>
          </div>

          <div className="bg-white rounded-lg shadow p-6 space-y-4">
            <h2 className="text-xl font-semibold">{t('macrolab.indicatorSelection')}</h2>
            {indicatorCategories.length > 0 ? (
              <div className="space-y-3">
                {indicatorCategories.map(cat => (
                  <div key={cat}>
                    <h4 className="text-sm font-medium text-gray-600 mb-1">{cat}</h4>
                    <div className="flex flex-wrap gap-2">
                      {indicators.filter(i => i.category === cat).map(ind => (
                        <button
                          key={ind.indicator_code}
                          onClick={() => {
                            setSelectedIndicators(prev =>
                              prev.includes(ind.indicator_code)
                                ? prev.filter(c => c !== ind.indicator_code)
                                : [...prev, ind.indicator_code]
                            )
                          }}
                          className={`px-2 py-1 text-xs rounded ${
                            selectedIndicators.includes(ind.indicator_code)
                              ? 'bg-blue-100 text-blue-700 border border-blue-300'
                              : 'bg-gray-100 text-gray-600 border border-gray-200'
                          }`}
                        >
                          {ind.indicator_name}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-sm">{t('common.loading')}</p>
            )}
            <p className="text-xs text-gray-500">留空使用全部指标</p>
          </div>

          <div className="bg-white rounded-lg shadow p-6 space-y-4">
            <h2 className="text-xl font-semibold">{t('macrolab.assetUniverse')}</h2>
            <p className="text-sm text-gray-500">{t('macrolab.assetUniverseDesc')}</p>
            <select value={assetSource} onChange={e => setAssetSource(e.target.value)} className="w-full border rounded-md px-3 py-2">
              <option value="sample">Sample</option>
              <option value="csv">CSV</option>
            </select>
          </div>

          <div className="lg:col-span-2">
            <button
              onClick={runAnalysis}
              disabled={loading}
              className="w-full bg-blue-500 text-white py-3 rounded-lg hover:bg-blue-600 disabled:opacity-50 flex items-center justify-center"
            >
              {loading ? (
                <>
                  <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                    <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                    <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                  </svg>
                  {t('macrolab.executing')}
                </>
              ) : t('macrolab.runMacroAnalysis')}
            </button>
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      {/* Empty State */}
      {!result && !loading && activeTab !== 'config' && (
        <div className="bg-white rounded-lg shadow p-12 text-center">
          <p className="text-gray-600 text-lg">{t('macrolab.emptyState')}</p>
        </div>
      )}

      {/* Overview Tab */}
      {activeTab === 'overview' && result && (
        <div className="space-y-6">
          <div className="grid grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('macrolab.runId')}</p>
              <p className="font-mono text-sm">{result.run_id}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('macrolab.dataRangeLabel')}</p>
              <p className="font-semibold">{String(result.summary.start_date)} ~ {String(result.summary.end_date)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('macrolab.indicatorCount')}</p>
              <p className="text-2xl font-bold">{String(result.summary.n_indicators)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('macrolab.assetCount')}</p>
              <p className="text-2xl font-bold">{String(result.summary.n_assets)}</p>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('macrolab.currentRegime')}</p>
              <p className="text-xl font-bold text-blue-600">{String(result.summary.current_regime || '-')}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('macrolab.macroScore')}</p>
              <p className="text-2xl font-bold">{fmtNum(result.summary.current_macro_score, 2)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">数据覆盖率</p>
              <p className="text-2xl font-bold">{fmtPct(result.summary.data_coverage)}</p>
            </div>
          </div>

          {result.quality_warnings.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <h3 className="font-semibold text-yellow-800 mb-2">{t('macrolab.qualityWarnings')}</h3>
              {result.quality_warnings.map((w, i) => (
                <div key={i} className="text-yellow-700 text-sm">⚠️ {w}</div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Indicators Tab */}
      {activeTab === 'indicators' && result && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">宏观指标时间序列</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left">日期</th>
                    {result.indicator_series.length > 0 && Object.keys(result.indicator_series[0]).filter(k => k !== 'date').slice(0, 10).map(k => (
                      <th key={k} className="px-4 py-2 text-right">{k}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {result.indicator_series.slice(0, 30).map((row, i) => (
                    <tr key={i} className="border-t">
                      <td className="px-4 py-2">{String(row.date)}</td>
                      {Object.keys(row).filter(k => k !== 'date').slice(0, 10).map(k => (
                        <td key={k} className="px-4 py-2 text-right font-mono">{fmtNum(row[k], 2)}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {result.indicator_series.length > 30 && (
              <p className="text-sm text-gray-500 mt-2">显示前30条，共{result.indicator_series.length}条</p>
            )}
          </div>

          {result.macro_asset_correlations.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">宏观-资产相关性</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-2 text-left">指标</th>
                      <th className="px-4 py-2 text-left">资产</th>
                      <th className="px-4 py-2 text-left">Horizon</th>
                      <th className="px-4 py-2 text-right">相关系数</th>
                      <th className="px-4 py-2 text-right">观测数</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.macro_asset_correlations.slice(0, 50).map((item, i) => (
                      <tr key={i} className="border-t">
                        <td className="px-4 py-2">{String(item.indicator_code)}</td>
                        <td className="px-4 py-2">{String(item.asset_code)}</td>
                        <td className="px-4 py-2">{String(item.horizon)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtNum(item.correlation)}</td>
                        <td className="px-4 py-2 text-right">{String(item.n_obs)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Regime Tab */}
      {activeTab === 'regime' && result && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">经济周期序列</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left">日期</th>
                    <th className="px-4 py-2 text-left">增长-通胀周期</th>
                    <th className="px-4 py-2 text-right">宏观评分</th>
                    <th className="px-4 py-2 text-right">增长评分</th>
                    <th className="px-4 py-2 text-right">通胀评分</th>
                    <th className="px-4 py-2 text-right">流动性评分</th>
                    <th className="px-4 py-2 text-right">置信度</th>
                  </tr>
                </thead>
                <tbody>
                  {result.regime_series.slice(0, 50).map((item, i) => (
                    <tr key={i} className={`border-t ${i === 0 ? 'bg-blue-50' : ''}`}>
                      <td className="px-4 py-2">{String(item.date)}</td>
                      <td className="px-4 py-2 font-medium">{String(item.growth_inflation_regime)}</td>
                      <td className="px-4 py-2 text-right font-mono">{fmtNum(item.macro_score, 2)}</td>
                      <td className="px-4 py-2 text-right font-mono">{fmtNum(item.growth_score, 2)}</td>
                      <td className="px-4 py-2 text-right font-mono">{fmtNum(item.inflation_score, 2)}</td>
                      <td className="px-4 py-2 text-right font-mono">{fmtNum(item.liquidity_score, 2)}</td>
                      <td className="px-4 py-2 text-right font-mono">{fmtNum(item.regime_confidence, 2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {result.asset_performance_by_regime.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">不同周期下的资产表现</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-2 text-left">周期</th>
                      <th className="px-4 py-2 text-left">资产</th>
                      <th className="px-4 py-2 text-left">类别</th>
                      <th className="px-4 py-2 text-right">月均收益</th>
                      <th className="px-4 py-2 text-right">月波动率</th>
                      <th className="px-4 py-2 text-right">正收益比例</th>
                      <th className="px-4 py-2 text-right">观测数</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.asset_performance_by_regime.map((item, i) => (
                      <tr key={i} className="border-t">
                        <td className="px-4 py-2">{String(item.regime)}</td>
                        <td className="px-4 py-2 font-medium">{String(item.asset_name || item.asset_code)}</td>
                        <td className="px-4 py-2 text-gray-500">{String(item.asset_class)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(item.mean_return_1m)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(item.volatility_1m)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(item.positive_ratio)}</td>
                        <td className="px-4 py-2 text-right">{String(item.n_obs)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Rotation Tab */}
      {activeTab === 'rotation' && result && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">轮动信号</h3>
          {result.rotation_signals.length > 0 ? (
            <div className="space-y-4">
              {result.rotation_signals.map((sig, i) => (
                <div key={i} className="border rounded-lg p-4">
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium text-lg">{String(sig.asset_class)}</span>
                    <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                      String(sig.signal) === 'overweight' ? 'bg-green-100 text-green-700' :
                      String(sig.signal) === 'underweight' ? 'bg-red-100 text-red-700' :
                      'bg-gray-100 text-gray-700'
                    }`}>
                      {String(sig.signal)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mb-1">评分: {fmtNum(sig.score, 2)}</p>
                  <p className="text-sm text-gray-500">{String(sig.reason)}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-500">无轮动信号</p>
          )}
        </div>
      )}

      {/* Score Tab */}
      {activeTab === 'score' && result && (
        <div className="bg-white rounded-lg shadow p-6">
          <h3 className="text-lg font-semibold mb-4">宏观评分时间序列</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-2 text-left">日期</th>
                  <th className="px-4 py-2 text-right">综合评分</th>
                  <th className="px-4 py-2 text-right">增长</th>
                  <th className="px-4 py-2 text-right">通胀</th>
                  <th className="px-4 py-2 text-right">流动性</th>
                  <th className="px-4 py-2 text-right">信用</th>
                  <th className="px-4 py-2 text-right">利率</th>
                  <th className="px-4 py-2 text-right">覆盖率</th>
                </tr>
              </thead>
              <tbody>
                {result.macro_score_series.slice(0, 50).map((item, i) => (
                  <tr key={i} className={`border-t ${i === 0 ? 'bg-blue-50' : ''}`}>
                    <td className="px-4 py-2">{String(item.date)}</td>
                    <td className="px-4 py-2 text-right font-mono font-bold">{fmtNum(item.macro_score, 2)}</td>
                    <td className="px-4 py-2 text-right font-mono">{fmtNum(item.growth_score, 2)}</td>
                    <td className="px-4 py-2 text-right font-mono">{fmtNum(item.inflation_score, 2)}</td>
                    <td className="px-4 py-2 text-right font-mono">{fmtNum(item.liquidity_score, 2)}</td>
                    <td className="px-4 py-2 text-right font-mono">{fmtNum(item.credit_score, 2)}</td>
                    <td className="px-4 py-2 text-right font-mono">{fmtNum(item.interest_rate_score, 2)}</td>
                    <td className="px-4 py-2 text-right font-mono">{fmtPct(item.data_coverage)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Report Tab */}
      {activeTab === 'report' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">{t('macrolab.generateMacroReport')}</h3>
            <button onClick={generateReport} className="px-4 py-2 border rounded-lg hover:bg-gray-50">
              {t('common.generate')}
            </button>
          </div>
          {report ? (
            <pre className="whitespace-pre-wrap text-sm bg-gray-50 p-4 rounded-lg max-h-[600px] overflow-y-auto">{report}</pre>
          ) : (
            <div className="text-center text-gray-500 py-8">点击"生成"按钮生成宏观分析报告</div>
          )}
        </div>
      )}

      {/* Risk Disclaimer */}
      <div className="text-xs text-gray-500 text-center">{t('macrolab.riskDisclaimerText')}</div>
    </div>
  )
}
