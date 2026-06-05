'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface Strategy {
  strategy_type: string
  display_name: string
  description: string
  parameters: Array<{ name: string; type: string; description: string }>
}

interface BacktestResult {
  run_id: string
  status: string
  summary: Record<string, unknown>
  nav_series: Array<{ date: string; nav: number }>
  benchmark_nav_series: Array<{ date: string; nav: number }>
  risk_metrics: Record<string, unknown>
  relative_metrics: Record<string, unknown>
  annual_returns: Array<Record<string, unknown>>
  monthly_returns: Array<Record<string, unknown>>
  trades: Array<Record<string, unknown>>
  positions: Array<Record<string, unknown>>
  turnover_series: Array<{ date: string; turnover: number }>
  sensitivity_results: Array<Record<string, unknown>>
  quality_warnings: string[]
  report_available: boolean
}

export default function BacktestLabPage() {
  const { t } = useTranslation()
  const [strategies, setStrategies] = useState<Strategy[]>([])
  const [selectedStrategy, setSelectedStrategy] = useState('momentum_rotation')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<BacktestResult | null>(null)
  const [report, setReport] = useState<string | null>(null)
  const [activeTab, setActiveTab] = useState('config')

  // Form state
  const [startDate, setStartDate] = useState('2016-01-01')
  const [endDate, setEndDate] = useState('2025-12-31')
  const [frequency, setFrequency] = useState('monthly')
  const [initialCapital, setInitialCapital] = useState('1000000')
  const [lookback, setLookback] = useState('12')
  const [topN, setTopN] = useState('2')
  const [commissionRate, setCommissionRate] = useState('0.0003')
  const [slippageRate, setSlippageRate] = useState('0.0005')
  const [signalLag, setSignalLag] = useState('1')

  useEffect(() => {
    fetchStrategies()
  }, [])

  const fetchStrategies = async () => {
    try {
      const res = await fetch(`${API_BASE}/api/v1/backtest/strategies`)
      const data = await res.json()
      setStrategies(data.strategies)
    } catch (e) {
      console.error('Failed to fetch strategies:', e)
    }
  }

  const runBacktest = async () => {
    setLoading(true)
    setResult(null)
    setReport(null)

    try {
      const body: Record<string, unknown> = {
        strategy_type: selectedStrategy,
        price_source: 'sample',
        start_date: startDate,
        end_date: endDate,
        frequency: frequency,
        initial_capital: parseFloat(initialCapital),
        signal_lag: parseInt(signalLag),
        costs: {
          commission_rate: parseFloat(commissionRate),
          slippage_rate: parseFloat(slippageRate),
        },
        constraints: {
          long_only: true,
          max_weight: 0.6,
          cash_asset: 'CASH',
        },
      }

      if (selectedStrategy === 'momentum_rotation') {
        body.strategy_params = {
          lookback: parseInt(lookback),
          top_n: parseInt(topN),
          safe_asset: 'CASH',
          require_positive_momentum: true,
        }
      } else if (selectedStrategy === 'moving_average_timing') {
        body.strategy_params = {
          ma_window: parseInt(lookback),
          safe_asset: 'CASH',
        }
      } else if (selectedStrategy === 'factor_long_only') {
        body.strategy_params = {
          lookback: parseInt(lookback),
          top_quantile: 0.2,
          max_positions: 10,
        }
      }

      const res = await fetch(`${API_BASE}/api/v1/backtest/run`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      })

      if (!res.ok) {
        const err = await res.json()
        throw new Error(err.detail || 'Backtest failed')
      }

      const data = await res.json()
      setResult(data)
      setActiveTab('overview')
    } catch (e: unknown) {
      const error = e as Error
      alert(`${t('backtestlab.backtestFailed')}: ${error.message}`)
    } finally {
      setLoading(false)
    }
  }

  const generateReport = async () => {
    if (!result) return
    try {
      const res = await fetch(`${API_BASE}/api/v1/backtest/runs/${result.run_id}/report`, {
        method: 'POST',
      })
      const data = await res.json()
      setReport(data.content)
      setActiveTab('report')
    } catch (e: unknown) {
      const error = e as Error
      alert(`${t('backtestlab.reportFailed')}: ${error.message}`)
    }
  }

  const fmtPct = (val: unknown) => {
    if (val == null || typeof val !== 'number') return 'N/A'
    return (val * 100).toFixed(2) + '%'
  }

  const fmtNum = (val: unknown, decimals = 4) => {
    if (val == null || typeof val !== 'number') return 'N/A'
    return val.toFixed(decimals)
  }

  const tabs = [
    { key: 'config', label: t('backtestlab.config') },
    { key: 'overview', label: t('backtestlab.overview'), disabled: !result },
    { key: 'performance', label: t('backtestlab.performance'), disabled: !result },
    { key: 'risk', label: t('backtestlab.risk'), disabled: !result },
    { key: 'trades', label: t('backtestlab.trades'), disabled: !result },
    { key: 'sensitivity', label: t('backtestlab.sensitivity'), disabled: !result },
    { key: 'report', label: t('backtestlab.report'), disabled: !result },
  ]

  return (
    <div className="container mx-auto py-6 space-y-6">
      <div>
        <h1 className="text-3xl font-bold">{t('backtestlab.title')}</h1>
        <p className="text-gray-500 mt-1">
          {t('backtestlab.subtitle')}
        </p>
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

      {/* Configuration Tab */}
      {activeTab === 'config' && (
        <div className="bg-white rounded-lg shadow p-6 space-y-4">
          <h2 className="text-xl font-semibold">{t('backtestlab.strategyConfig')}</h2>
          <p className="text-sm text-gray-500">{t('backtestlab.strategyConfigDesc')}</p>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.strategyType')}</label>
              <select
                value={selectedStrategy}
                onChange={e => setSelectedStrategy(e.target.value)}
                className="w-full border rounded-md px-3 py-2"
              >
                {strategies.map(s => (
                  <option key={s.strategy_type} value={s.strategy_type}>
                    {s.display_name}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.rebalanceFreq')}</label>
              <select
                value={frequency}
                onChange={e => setFrequency(e.target.value)}
                className="w-full border rounded-md px-3 py-2"
              >
                <option value="daily">{t('factorlab.daily')}</option>
                <option value="weekly">{t('backtestlab.weekly') || 'Weekly'}</option>
                <option value="monthly">{t('factorlab.monthly')}</option>
                <option value="quarterly">{t('backtestlab.quarterly') || 'Quarterly'}</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.startDate')}</label>
              <input type="date" value={startDate} onChange={e => setStartDate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.endDate')}</label>
              <input type="date" value={endDate} onChange={e => setEndDate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.initialCapital')}</label>
              <input type="number" value={initialCapital} onChange={e => setInitialCapital(e.target.value)} className="w-full border rounded-md px-3 py-2" />
            </div>
          </div>

          {(selectedStrategy === 'momentum_rotation' || selectedStrategy === 'moving_average_timing' || selectedStrategy === 'factor_long_only') && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {selectedStrategy === 'momentum_rotation' ? t('backtestlab.lookback') : t('backtestlab.maWindow')}
                </label>
                <input type="number" value={lookback} onChange={e => setLookback(e.target.value)} className="w-full border rounded-md px-3 py-2" />
              </div>
              {selectedStrategy === 'momentum_rotation' && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.topN')}</label>
                  <input type="number" value={topN} onChange={e => setTopN(e.target.value)} className="w-full border rounded-md px-3 py-2" />
                </div>
              )}
            </div>
          )}

          <div className="grid grid-cols-3 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.signalLag')}</label>
              <input type="number" value={signalLag} onChange={e => setSignalLag(e.target.value)} className="w-full border rounded-md px-3 py-2" />
              <p className="text-xs text-gray-500 mt-1">{t('backtestlab.signalLagDesc')}</p>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.commissionRate')}</label>
              <input type="text" value={commissionRate} onChange={e => setCommissionRate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">{t('backtestlab.slippageRate')}</label>
              <input type="text" value={slippageRate} onChange={e => setSlippageRate(e.target.value)} className="w-full border rounded-md px-3 py-2" />
            </div>
          </div>

          <button
            onClick={runBacktest}
            disabled={loading}
            className="w-full bg-blue-500 text-white py-3 rounded-lg hover:bg-blue-600 disabled:opacity-50 flex items-center justify-center"
          >
            {loading ? (
              <>
                <svg className="animate-spin -ml-1 mr-3 h-5 w-5 text-white" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                {t('common.running')}
              </>
            ) : (
              <>
                <svg className="-ml-1 mr-3 h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M14.752 11.168l-3.197-2.132A1 1 0 0010 9.87v4.263a1 1 0 001.555.832l3.197-2.132a1 1 0 000-1.664z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                {t('backtestlab.runBacktest')}
              </>
            )}
          </button>
        </div>
      )}

      {/* Overview Tab */}
      {activeTab === 'overview' && result && (
        <div className="space-y-4">
          <div className="grid grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.strategyTypeLabel')}</p>
              <p className="text-2xl font-bold">{String(result.summary.strategy_type_name || result.summary.strategy_type)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.totalReturn')}</p>
              <p className="text-2xl font-bold">{fmtPct(result.summary.total_return)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.annualReturn')}</p>
              <p className="text-2xl font-bold">{fmtPct(result.summary.annual_return)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.sharpe')}</p>
              <p className="text-2xl font-bold">{fmtNum(result.summary.sharpe_ratio, 2)}</p>
            </div>
          </div>

          <div className="grid grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.maxDrawdown')}</p>
              <p className="text-2xl font-bold text-red-500">{fmtPct(result.summary.max_drawdown)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.benchmarkReturn')}</p>
              <p className="text-2xl font-bold">{fmtPct(result.summary.benchmark_total_return)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.excessReturn')}</p>
              <p className="text-2xl font-bold">{fmtPct(result.summary.excess_total_return)}</p>
            </div>
            <div className="bg-white rounded-lg shadow p-4">
              <p className="text-sm text-gray-500">{t('backtestlab.informationRatio')}</p>
              <p className="text-2xl font-bold">{fmtNum(result.summary.information_ratio, 2)}</p>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">{t('backtestlab.navCurve')}</h3>
            <div className="h-64 flex items-center justify-center text-gray-500 bg-gray-50 rounded">
              {t('backtestlab.navDataPoints').replace('{count}', String(result.nav_series.length)).replace('{nav}', typeof result.summary.final_nav === 'number' ? (result.summary.final_nav as number).toFixed(2) : 'N/A')}
            </div>
          </div>

          {result.quality_warnings.length > 0 && (
            <div className="bg-white rounded-lg shadow p-6">
              <h3 className="text-lg font-semibold mb-4">{t('backtestlab.qualityWarnings')}</h3>
              <div className="flex flex-wrap gap-2">
                {result.quality_warnings.map((w, i) => (
                  <span key={i} className="px-3 py-1 border rounded-full text-sm text-yellow-700 bg-yellow-50">
                    {w}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Performance Tab */}
      {activeTab === 'performance' && result && (
        <div className="space-y-4">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">{t('backtestlab.annualReturns')}</h3>
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2">{t('backtestlab.year')}</th>
                  <th className="text-right py-2">{t('backtestlab.strategyReturn')}</th>
                  <th className="text-right py-2">{t('backtestlab.benchmarkReturnCol')}</th>
                  <th className="text-right py-2">{t('backtestlab.excessReturnCol')}</th>
                </tr>
              </thead>
              <tbody>
                {result.annual_returns.map((ar, i) => (
                  <tr key={i} className="border-b">
                    <td className="py-2">{String(ar.year)}</td>
                    <td className="text-right">{fmtPct(ar.strategy_return)}</td>
                    <td className="text-right">{fmtPct(ar.benchmark_return)}</td>
                    <td className="text-right">{fmtPct(ar.excess_return)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-2">{t('backtestlab.monthlyReturns')}</h3>
            <p className="text-sm text-gray-500 mb-4">{result.monthly_returns.length} {t('backtestlab.month') || 'months'}</p>
            <div className="overflow-x-auto">
              <table className="text-xs">
                <thead>
                  <tr>
                    <th className="px-1">{t('backtestlab.year')}</th>
                    {[1,2,3,4,5,6,7,8,9,10,11,12].map(m => (
                      <th key={m} className="px-1">{m}{t('backtestlab.month') || 'M'}</th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {Array.from(new Set(result.monthly_returns.map(m => String(m.year)))).map(year => (
                    <tr key={year}>
                      <td className="px-1 font-bold">{year}</td>
                      {[1,2,3,4,5,6,7,8,9,10,11,12].map(month => {
                        const mr = result.monthly_returns.find(m => String(m.year) === year && m.month === month)
                        const val = mr?.strategy_return as number | undefined
                        const bg = val == null ? '' : val > 0 ? 'bg-green-100' : val < 0 ? 'bg-red-100' : ''
                        return (
                          <td key={month} className={`px-1 text-center ${bg}`}>
                            {val != null ? (val * 100).toFixed(1) : ''}
                          </td>
                        )
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Risk Tab */}
      {activeTab === 'risk' && result && (
        <div className="grid grid-cols-2 gap-4">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">{t('backtestlab.absoluteRisk')}</h3>
            <table className="w-full text-sm">
              <tbody>
                {Object.entries(result.risk_metrics).map(([key, val]) => (
                  <tr key={key} className="border-b">
                    <td className="py-1 text-gray-500">{key}</td>
                    <td className="py-1 text-right font-mono">
                      {typeof val === 'number' ? (key.includes('return') || key.includes('drawdown') || key.includes('var') || key.includes('cvar') ? fmtPct(val) : fmtNum(val)) : String(val)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-4">{t('backtestlab.relativeBenchmark')}</h3>
            <table className="w-full text-sm">
              <tbody>
                {Object.entries(result.relative_metrics).map(([key, val]) => (
                  <tr key={key} className="border-b">
                    <td className="py-1 text-gray-500">{key}</td>
                    <td className="py-1 text-right font-mono">
                      {typeof val === 'number' ? fmtNum(val) : String(val)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Trades Tab */}
      {activeTab === 'trades' && result && (
        <div className="space-y-4">
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-2">{t('backtestlab.tradeRecords')}</h3>
            <p className="text-sm text-gray-500 mb-4">{t('backtestlab.totalTrades').replace('{count}', String(result.trades.length))}</p>
            <div className="overflow-x-auto max-h-96 overflow-y-auto">
              <table className="w-full text-xs">
                <thead className="sticky top-0 bg-white">
                  <tr className="border-b">
                    <th className="text-left py-1">{t('backtestlab.date')}</th>
                    <th className="text-left py-1">{t('backtestlab.asset')}</th>
                    <th className="text-left py-1">{t('backtestlab.direction')}</th>
                    <th className="text-right py-1">{t('backtestlab.weightChange')}</th>
                    <th className="text-right py-1">{t('backtestlab.tradeAmount')}</th>
                    <th className="text-right py-1">{t('backtestlab.cost')}</th>
                  </tr>
                </thead>
                <tbody>
                  {result.trades.slice(0, 100).map((trade, i) => (
                    <tr key={i} className="border-b">
                      <td className="py-1">{String(trade.date)}</td>
                      <td className="py-1">{String(trade.symbol)}</td>
                      <td className="py-1">
                        <span className={`px-2 py-0.5 rounded text-xs ${trade.trade_type === 'buy' ? 'bg-blue-100 text-blue-800' : 'bg-red-100 text-red-800'}`}>
                          {trade.trade_type === 'buy' ? t('backtestlab.buy') : t('backtestlab.sell')}
                        </span>
                      </td>
                      <td className="py-1 text-right">{fmtPct(trade.trade_weight)}</td>
                      <td className="py-1 text-right">{typeof trade.trade_value === 'number' ? trade.trade_value.toLocaleString() : String(trade.trade_value)}</td>
                      <td className="py-1 text-right">{typeof trade.total_cost === 'number' ? trade.total_cost.toFixed(2) : String(trade.total_cost)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-2">{t('backtestlab.positionSnapshot')}</h3>
            <p className="text-sm text-gray-500 mb-4">{t('backtestlab.totalPositions').replace('{count}', String(result.positions.length))}</p>
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-1">{t('backtestlab.date')}</th>
                  <th className="text-left py-1">{t('backtestlab.asset')}</th>
                  <th className="text-right py-1">{t('backtestlab.weight')}</th>
                  <th className="text-right py-1">{t('backtestlab.marketValue')}</th>
                </tr>
              </thead>
              <tbody>
                {result.positions.slice(-10).map((p, i) => (
                  <tr key={i} className="border-b">
                    <td className="py-1">{String(p.date)}</td>
                    <td className="py-1">{String(p.symbol)}</td>
                    <td className="py-1 text-right">{fmtPct(p.weight)}</td>
                    <td className="py-1 text-right">{typeof p.market_value === 'number' ? p.market_value.toLocaleString() : String(p.market_value)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Sensitivity Tab */}
      {activeTab === 'sensitivity' && result && (
        result.sensitivity_results.length > 0 ? (
          <div className="bg-white rounded-lg shadow p-6">
            <h3 className="text-lg font-semibold mb-2">{t('backtestlab.sensitivityAnalysis')}</h3>
            <p className="text-sm text-gray-500 mb-4">{t('backtestlab.sensitivityDesc')}</p>
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b">
                  <th className="text-left py-2">{t('backtestlab.parameter')}</th>
                  <th className="text-right py-2">{t('backtestlab.totalReturn')}</th>
                  <th className="text-right py-2">{t('backtestlab.annualReturn')}</th>
                  <th className="text-right py-2">{t('backtestlab.sharpe')}</th>
                  <th className="text-right py-2">{t('backtestlab.maxDrawdown')}</th>
                </tr>
              </thead>
              <tbody>
                {result.sensitivity_results.map((s, i) => (
                  <tr key={i} className="border-b">
                    <td className="py-2">{JSON.stringify(s.parameters)}</td>
                    <td className="py-2 text-right">{fmtPct(s.total_return)}</td>
                    <td className="py-2 text-right">{fmtPct(s.annual_return)}</td>
                    <td className="py-2 text-right">{fmtNum(s.sharpe_ratio, 2)}</td>
                    <td className="py-2 text-right">{fmtPct(s.max_drawdown)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
            {t('backtestlab.noSensitivity')}
          </div>
        )
      )}

      {/* Report Tab */}
      {activeTab === 'report' && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold">{t('backtestlab.backtestReport')}</h3>
            <button
              onClick={generateReport}
              className="px-4 py-2 border rounded-lg hover:bg-gray-50 flex items-center"
            >
              <svg className="-ml-1 mr-2 h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              {t('backtestlab.generateReport')}
            </button>
          </div>
          {report ? (
            <pre className="whitespace-pre-wrap text-sm bg-gray-50 p-4 rounded-lg max-h-[600px] overflow-y-auto">
              {report}
            </pre>
          ) : (
            <div className="text-center text-gray-500 py-8">
              {t('backtestlab.reportPlaceholder')}
            </div>
          )}
        </div>
      )}

      <div className="text-xs text-gray-500 text-center">
        {t('common.riskDisclaimer')}
      </div>
    </div>
  )
}
