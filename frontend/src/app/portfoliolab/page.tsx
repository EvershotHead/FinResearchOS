'use client'

import { useState } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface PortfolioResult {
  run_id: string
  status: string
  summary: Record<string, unknown>
  portfolio_nav: Array<Record<string, unknown>>
  portfolio_returns: Array<Record<string, unknown>>
  drawdown_series: Array<Record<string, unknown>>
  risk_metrics: Record<string, unknown>
  rolling_metrics: Array<Record<string, unknown>>
  asset_returns: Array<Record<string, unknown>>
  correlation_matrix: Array<Record<string, unknown>>
  risk_contributions: Array<Record<string, unknown>>
  return_contributions: Array<Record<string, unknown>>
  stress_results: Array<Record<string, unknown>>
  optimization_results: Array<Record<string, unknown>>
  macro_regime_performance: Array<Record<string, unknown>>
  quality_warnings: string[]
  skipped_assets: Array<Record<string, unknown>>
  report_available: boolean
}

export default function PortfolioLabPage() {
  const { t } = useTranslation()
  const [activeTab, setActiveTab] = useState('config')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<PortfolioResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [report, setReport] = useState<string | null>(null)

  // Config
  const [portfolioSource, setPortfolioSource] = useState('sample')
  const [priceSource, setPriceSource] = useState('sample')
  const [startDate, setStartDate] = useState('2016-01-01')
  const [endDate, setEndDate] = useState('2025-12-31')
  const [frequency, setFrequency] = useState('monthly')
  const [riskFreeRate, setRiskFreeRate] = useState('0.02')
  const [maxWeight, setMaxWeight] = useState('0.6')
  const [runOptimization, setRunOptimization] = useState(true)
  const [runStressTest, setRunStressTest] = useState(true)

  const runAnalysis = async () => {
    setLoading(true)
    setError(null)
    setResult(null)
    setReport(null)

    try {
      const res = await fetch(`${API_BASE}/api/v1/portfolio/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          portfolio_source: portfolioSource,
          price_source: priceSource,
          start_date: startDate,
          end_date: endDate,
          frequency,
          risk_free_rate: parseFloat(riskFreeRate),
          max_weight: parseFloat(maxWeight),
          run_optimization: runOptimization,
          run_stress_test: runStressTest,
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
      const res = await fetch(`${API_BASE}/api/v1/portfolio/runs/${result.run_id}/report`, { method: 'POST' })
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
    { key: 'config', label: t('portfoliolab.config') },
    { key: 'overview', label: t('portfoliolab.overview'), disabled: !result },
    { key: 'optimization', label: t('portfoliolab.optimization'), disabled: !result },
    { key: 'risk', label: t('portfoliolab.risk'), disabled: !result },
    { key: 'stress', label: t('portfoliolab.stressTest'), disabled: !result },
    { key: 'contribution', label: t('portfoliolab.contribution'), disabled: !result },
    { key: 'report', label: t('portfoliolab.report'), disabled: !result },
  ]

  return (
    <div className="container mx-auto py-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t('portfoliolab.title')}</h1>
        <p className="text-gray-500 mt-1">{t('portfoliolab.subtitle')}</p>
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
            <h2 className="text-xl font-semibold">{t('portfoliolab.dateRange')}</h2>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('portfoliolab.startDate')}</label>
                <input type="date" value={startDate} onChange={e => setStartDate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('portfoliolab.endDate')}</label>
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
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('portfoliolab.riskFreeRate')}</label>
                <input type="text" value={riskFreeRate} onChange={e => setRiskFreeRate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('portfoliolab.maxWeight')}</label>
              <input type="text" value={maxWeight} onChange={e => setMaxWeight(e.target.value)} className="w-full border rounded-md px-3 py-2" />
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6 space-y-4">
            <h2 className="text-xl font-semibold">{t('portfoliolab.assetSelection')}</h2>
            <p className="text-sm text-gray-500">{t('portfoliolab.assetSelectionDesc')}</p>
            <select value={portfolioSource} onChange={e => setPortfolioSource(e.target.value)} className="w-full border rounded-md px-3 py-2">
              <option value="sample">Sample Portfolio</option>
              <option value="upload">Upload CSV</option>
            </select>
            <select value={priceSource} onChange={e => setPriceSource(e.target.value)} className="w-full border rounded-md px-3 py-2">
              <option value="sample">Sample Prices</option>
              <option value="csv">CSV</option>
            </select>
            <label className="flex items-center">
              <input type="checkbox" checked={runOptimization} onChange={e => setRunOptimization(e.target.checked)} className="mr-2" />
              <span className="text-sm text-gray-700">运行组合优化</span>
            </label>
            <label className="flex items-center">
              <input type="checkbox" checked={runStressTest} onChange={e => setRunStressTest(e.target.checked)} className="mr-2" />
              <span className="text-sm text-gray-700">运行压力测试</span>
            </label>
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
                  {t('portfoliolab.executing')}
                </>
              ) : t('portfoliolab.runPortfolioAnalysis')}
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
          <p className="text-gray-600 text-lg">{t('portfoliolab.emptyState')}</p>
        </div>
      )}

      {/* Overview Tab */}
      {activeTab === 'overview' && result && (
        <div className="space-y-6">
          <div className="grid grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.runId')}</p>
              <p className="font-mono text-sm">{result.run_id}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.dataRangeLabel')}</p>
              <p className="font-semibold">{String(result.summary.start_date)} ~ {String(result.summary.end_date)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.assetCount')}</p>
              <p className="text-2xl font-bold">{String(result.summary.n_assets)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.optimizationMethodLabel')}</p>
              <p className="font-medium">{String(result.summary.n_observations)} 观测</p>
            </div>
          </div>

          <div className="grid grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.annualizedReturn')}</p>
              <p className="text-2xl font-bold">{fmtPct(result.summary.annual_return)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.annualizedVolatility')}</p>
              <p className="text-2xl font-bold">{fmtPct(result.summary.annual_volatility)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.sharpeRatio')}</p>
              <p className="text-2xl font-bold">{fmtNum(result.summary.sharpe_ratio, 2)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('portfoliolab.maxDrawdown')}</p>
              <p className="text-2xl font-bold text-red-500">{fmtPct(result.summary.max_drawdown)}</p>
            </div>
          </div>

          {result.quality_warnings.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <h3 className="font-semibold text-yellow-800 mb-2">{t('portfoliolab.qualityWarnings')}</h3>
              {result.quality_warnings.map((w, i) => (
                <div key={i} className="text-yellow-700 text-sm">⚠️ {w}</div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Optimization Tab */}
      {activeTab === 'optimization' && result && (
        <div className="space-y-6">
          {result.optimization_results.length > 0 ? (
            result.optimization_results.map((opt, i) => (
              <div key={i} className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold mb-4">{String(opt.method)}</h3>
                <div className="grid grid-cols-4 gap-4 mb-4">
                  <div>
                    <p className="text-sm text-gray-500">预期收益</p>
                    <p className="font-semibold">{fmtPct(opt.expected_return)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">预期波动率</p>
                    <p className="font-semibold">{fmtPct(opt.expected_volatility)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">预期夏普</p>
                    <p className="font-semibold">{fmtNum(opt.expected_sharpe, 2)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">状态</p>
                    <p className="font-semibold">{String(opt.optimization_status)}</p>
                  </div>
                </div>
                {Array.isArray(opt.weights) && (
                  <div className="overflow-x-auto">
                    <table className="w-full text-sm">
                      <thead className="bg-gray-50">
                        <tr>
                          <th className="px-4 py-2 text-left">资产</th>
                          <th className="px-4 py-2 text-right">权重</th>
                        </tr>
                      </thead>
                      <tbody>
                        {(opt.weights as Array<Record<string, unknown>>).map((w, j) => (
                          <tr key={j} className="border-t">
                            <td className="px-4 py-2">{String(w.symbol || w.asset_name || `Asset ${j}`)}</td>
                            <td className="px-4 py-2 text-right font-mono">{fmtPct(w.weight)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            ))
          ) : (
            <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
              未运行优化分析
            </div>
          )}
        </div>
      )}

      {/* Risk Tab */}
      {activeTab === 'risk' && result && (
        <div className="grid grid-cols-2 gap-6">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">风险指标</h3>
            <table className="w-full text-sm">
              <tbody>
                {[
                  ['总收益', result.risk_metrics.total_return, true],
                  ['年化收益', result.risk_metrics.annual_return, true],
                  ['年化波动率', result.risk_metrics.annual_volatility, true],
                  ['夏普比率', result.risk_metrics.sharpe_ratio, false],
                  ['索提诺比率', result.risk_metrics.sortino_ratio, false],
                  ['卡尔马比率', result.risk_metrics.calmar_ratio, false],
                  ['最大回撤', result.risk_metrics.max_drawdown, true],
                  ['VaR(95%)', result.risk_metrics.var_95, true],
                  ['VaR(99%)', result.risk_metrics.var_99, true],
                  ['CVaR(95%)', result.risk_metrics.cvar_95, true],
                  ['偏度', result.risk_metrics.skewness, false],
                  ['峰度', result.risk_metrics.kurtosis, false],
                  ['胜率', result.risk_metrics.win_rate, true],
                ].map(([label, val, isPct], i) => (
                  <tr key={i} className="border-b">
                    <td className="py-2 text-gray-500">{String(label)}</td>
                    <td className="py-2 text-right font-mono">{isPct ? fmtPct(val) : fmtNum(val as number)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">资产相关性矩阵</h3>
            {result.correlation_matrix.length > 0 ? (
              <div className="overflow-x-auto text-xs">
                <table className="w-full">
                  <tbody>
                    {result.correlation_matrix.slice(0, 10).map((row, i) => (
                      <tr key={i}>
                        {Object.values(row).slice(0, 10).map((val, j) => (
                          <td key={j} className="px-1 py-1 text-center font-mono" style={{
                            backgroundColor: typeof val === 'number' ? `hsl(${(1 - Math.abs(val)) * 120}, 70%, 85%)` : 'transparent'
                          }}>
                            {typeof val === 'number' ? val.toFixed(2) : String(val)}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <p className="text-gray-500">无相关性数据</p>
            )}
          </div>
        </div>
      )}

      {/* Stress Test Tab */}
      {activeTab === 'stress' && result && (
        <div className="space-y-4">
          {result.stress_results.length > 0 ? (
            result.stress_results.map((stress, i) => (
              <div key={i} className="bg-white rounded-lg shadow p-6">
                <h3 className="text-lg font-semibold mb-2">{String(stress.scenario_name)}</h3>
                <p className="text-sm text-gray-500 mb-4">{String(stress.description)}</p>
                <div className="grid grid-cols-3 gap-4">
                  <div>
                    <p className="text-sm text-gray-500">组合收益</p>
                    <p className="text-xl font-bold text-red-600">{fmtPct(stress.portfolio_return)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">冲击后净值</p>
                    <p className="text-xl font-bold">{fmtNum(stress.portfolio_nav_after_shock, 4)}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">最差贡献者</p>
                    <p className="font-medium">{String(stress.worst_asset_contributor)}</p>
                  </div>
                </div>
              </div>
            ))
          ) : (
            <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
              未运行压力测试
            </div>
          )}
        </div>
      )}

      {/* Contribution Tab */}
      {activeTab === 'contribution' && result && (
        <div className="space-y-6">
          {result.risk_contributions.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">风险贡献</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-2 text-left">资产</th>
                      <th className="px-4 py-2 text-left">类别</th>
                      <th className="px-4 py-2 text-right">权重</th>
                      <th className="px-4 py-2 text-right">边际风险贡献</th>
                      <th className="px-4 py-2 text-right">风险贡献</th>
                      <th className="px-4 py-2 text-right">风险贡献%</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.risk_contributions.map((rc, i) => (
                      <tr key={i} className="border-t">
                        <td className="px-4 py-2 font-medium">{String(rc.asset_name || rc.symbol)}</td>
                        <td className="px-4 py-2 text-gray-500">{String(rc.asset_class)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(rc.weight)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtNum(rc.marginal_risk_contribution as number)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtNum(rc.risk_contribution as number)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(rc.risk_contribution_pct)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {result.return_contributions.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">收益贡献</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-4 py-2 text-left">资产</th>
                      <th className="px-4 py-2 text-left">类别</th>
                      <th className="px-4 py-2 text-right">权重</th>
                      <th className="px-4 py-2 text-right">收益贡献</th>
                      <th className="px-4 py-2 text-right">收益贡献%</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.return_contributions.map((rc, i) => (
                      <tr key={i} className="border-t">
                        <td className="px-4 py-2 font-medium">{String(rc.asset_name || rc.symbol)}</td>
                        <td className="px-4 py-2 text-gray-500">{String(rc.asset_class)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(rc.weight)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(rc.total_return_contribution)}</td>
                        <td className="px-4 py-2 text-right font-mono">{fmtPct(rc.return_contribution_pct)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Report Tab */}
      {activeTab === 'report' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">{t('portfoliolab.generatePortfolioReport')}</h3>
            <button onClick={generateReport} className="px-4 py-2 border rounded-lg hover:bg-gray-50">
              {t('common.generate')}
            </button>
          </div>
          {report ? (
            <pre className="whitespace-pre-wrap text-sm bg-gray-50 p-4 rounded-lg max-h-[600px] overflow-y-auto">{report}</pre>
          ) : (
            <div className="text-center text-gray-500 py-8">点击"生成"按钮生成组合分析报告</div>
          )}
        </div>
      )}

      {/* Risk Disclaimer */}
      <div className="text-xs text-gray-500 text-center">{t('portfoliolab.riskDisclaimerText')}</div>
    </div>
  )
}
