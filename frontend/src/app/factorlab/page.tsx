'use client'

import { useState, useEffect } from 'react'
import api from '@/lib/api'
import { useTranslation } from '@/lib/i18n'

interface FactorInfo {
  name: string
  display_name: string
  category: string
  description: string
  formula: string
  required_fields: string[]
  default_direction: string
  window: number | null
}

interface ICSummary {
  factor_name: string
  horizon: string
  ic_mean: number
  ic_std: number
  ic_ir: number
  ic_t_stat: number
  ic_positive_ratio: number
  rank_ic_mean: number
  rank_ic_std: number
  rank_ic_ir: number
  rank_ic_t_stat: number
  rank_ic_positive_ratio: number
  n_dates: number
  n_observations: number
}

interface GroupReturn {
  group_id: number
  mean_return: number
  cumulative_return: number
  annualized_return: number
  annualized_volatility: number
  sharpe: number
  max_drawdown: number
  win_rate: number
}

interface GroupBacktest {
  factor_name: string
  horizon: string
  n_groups: number
  rebalance: string
  group_returns: GroupReturn[]
  long_short: {
    annualized_return: number
    annualized_volatility: number
    sharpe: number
    max_drawdown: number
    win_rate: number
    total_return: number
  } | null
  warnings: string[]
}

interface AnalysisResult {
  run_id: string
  status: string
  summary: {
    start_date: string
    end_date: string
    n_symbols_requested: number
    n_symbols_used: number
    n_dates: number
    n_factors: number
    horizons: number[]
    skipped_symbols: Array<{ symbol: string; reason: string }>
  }
  ic_summary: ICSummary[]
  ic_series: Array<{ date: string; factor: string; horizon: string; ic: number | null }>
  rank_ic_series: Array<{ date: string; factor: string; horizon: string; rank_ic: number | null }>
  group_backtest: GroupBacktest[]
  long_short_nav: Array<{ date: string; factor: string; horizon: string; nav: number }>
  factor_distribution: Array<{
    factor_name: string
    mean: number
    std: number
    min: number
    max: number
    median: number
    skew: number
    kurtosis: number
    n_valid: number
    n_missing: number
  }>
  quality_warnings: string[]
}

const AVAILABLE_FACTORS = [
  { name: 'momentum_20', category: 'momentum', display_name: '20日动量' },
  { name: 'momentum_60', category: 'momentum', display_name: '60日动量' },
  { name: 'momentum_120', category: 'momentum', display_name: '120日动量' },
  { name: 'reversal_5', category: 'reversal', display_name: '5日反转' },
  { name: 'reversal_20', category: 'reversal', display_name: '20日反转' },
  { name: 'volatility_20', category: 'volatility', display_name: '20日波动率' },
  { name: 'volatility_60', category: 'volatility', display_name: '60日波动率' },
  { name: 'turnover_proxy', category: 'liquidity', display_name: '换手率代理' },
  { name: 'amihud_illiquidity', category: 'liquidity', display_name: 'Amihud非流动性' },
  { name: 'volume_momentum_20', category: 'liquidity', display_name: '20日成交量动量' },
  { name: 'ma_gap_20', category: 'technical', display_name: '20日均线偏离' },
  { name: 'ma_gap_60', category: 'technical', display_name: '60日均线偏离' },
]

export default function FactorLab() {
  const { t } = useTranslation()
  const [activeTab, setActiveTab] = useState('config')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [error, setError] = useState<string | null>(null)

  // Configuration state
  const [dataSource, setDataSource] = useState('sample')
  const [universeInput, setUniverseInput] = useState('')
  const [startDate, setStartDate] = useState('2023-01-03')
  const [endDate, setEndDate] = useState('2024-02-26')
  const [selectedFactors, setSelectedFactors] = useState<string[]>(['momentum_20', 'reversal_5', 'volatility_20'])
  const [selectedHorizons, setSelectedHorizons] = useState<number[]>([5, 20])
  const [nGroups, setNGroups] = useState(5)
  const [rebalance, setRebalance] = useState('monthly')
  const [longShort, setLongShort] = useState(true)

  // Cleaning config
  const [missingMethod, setMissingMethod] = useState('drop')
  const [winsorizeEnabled, setWinsorizeEnabled] = useState(true)
  const [winsorizeMethod, setWinsorizeMethod] = useState('quantile')
  const [standardize, setStandardize] = useState('zscore')

  const handleRunAnalysis = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const universe = universeInput
        ? universeInput.split(/[,\n]/).map(s => s.trim()).filter(Boolean)
        : undefined

      const response = await api.post('/api/v1/factors/analyze', {
        universe,
        start_date: startDate,
        end_date: endDate,
        data_source: dataSource,
        factors: selectedFactors,
        horizons: selectedHorizons,
        cleaning: {
          missing: missingMethod,
          winsorize: {
            enabled: winsorizeEnabled,
            method: winsorizeMethod,
            lower: 0.01,
            upper: 0.99,
          },
          standardize: standardize,
          neutralize: {
            enabled: false,
            by_industry: false,
            by_market_cap: false,
          },
        },
        group_backtest: {
          enabled: true,
          n_groups: nGroups,
          rebalance: rebalance,
          long_short: longShort,
        },
      })

      setResult(response.data)
      setActiveTab('overview')
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  const toggleFactor = (factorName: string) => {
    setSelectedFactors(prev =>
      prev.includes(factorName)
        ? prev.filter(f => f !== factorName)
        : [...prev, factorName]
    )
  }

  const toggleHorizon = (horizon: number) => {
    setSelectedHorizons(prev =>
      prev.includes(horizon)
        ? prev.filter(h => h !== horizon)
        : [...prev, horizon]
    )
  }

  const formatPercent = (value: number | undefined | null) => {
    if (value === undefined || value === null) return 'N/A'
    return (value * 100).toFixed(2) + '%'
  }

  const formatNumber = (value: number | undefined | null, decimals = 4) => {
    if (value === undefined || value === null) return 'N/A'
    return value.toFixed(decimals)
  }

  return (
    <div className="max-w-7xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">{t('factorlab.title')}</h1>
      <p className="text-gray-600 mb-8">
        {t('factorlab.subtitle')}
      </p>

      {/* Tab Navigation */}
      <div className="flex space-x-1 mb-6 bg-gray-100 p-1 rounded-lg">
        {['config', 'overview', 'ic', 'backtest', 'distribution', 'quality', 'report'].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors ${
              activeTab === tab
                ? 'bg-white text-primary-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            {tab === 'config' ? t('factorlab.config') :
             tab === 'overview' ? t('factorlab.overview') :
             tab === 'ic' ? t('factorlab.icAnalysis') :
             tab === 'backtest' ? t('factorlab.groupBacktest') :
             tab === 'distribution' ? t('factorlab.factorDistribution') :
             tab === 'quality' ? t('factorlab.dataQuality') :
             t('factorlab.report')}
          </button>
        ))}
      </div>

      {/* Configuration Tab */}
      {activeTab === 'config' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Data Source & Universe */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('factorlab.dataSourceAndUniverse')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('factorlab.dataSource')}</label>
                <select
                  value={dataSource}
                  onChange={(e) => setDataSource(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="sample">Sample</option>
                  <option value="csv">CSV</option>
                  <option value="akshare">AKShare</option>
                  <option value="tushare">Tushare</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  {t('factorlab.universe')}
                </label>
                <textarea
                  value={universeInput}
                  onChange={(e) => setUniverseInput(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500 h-24"
                  placeholder="SAMPLE001&#10;SAMPLE002&#10;SAMPLE003"
                />
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('factorlab.startDate')}</label>
                  <input
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('factorlab.endDate')}</label>
                  <input
                    type="date"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Factor Selection */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('factorlab.factorSelection')}</h2>
            <div className="grid grid-cols-2 gap-2">
              {AVAILABLE_FACTORS.map((factor) => (
                <label
                  key={factor.name}
                  className={`flex items-center p-2 rounded cursor-pointer ${
                    selectedFactors.includes(factor.name)
                      ? 'bg-primary-50 border border-primary-200'
                      : 'bg-gray-50 border border-gray-200'
                  }`}
                >
                  <input
                    type="checkbox"
                    checked={selectedFactors.includes(factor.name)}
                    onChange={() => toggleFactor(factor.name)}
                    className="mr-2"
                  />
                  <div>
                    <div className="text-sm font-medium">{factor.display_name}</div>
                    <div className="text-xs text-gray-500">{factor.category}</div>
                  </div>
                </label>
              ))}
            </div>
          </div>

          {/* Horizon & Backtest Config */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('factorlab.horizonAndBacktest')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">{t('factorlab.horizon')}</label>
                <div className="flex space-x-2">
                  {[1, 5, 10, 20].map((h) => (
                    <button
                      key={h}
                      onClick={() => toggleHorizon(h)}
                      className={`px-4 py-2 rounded ${
                        selectedHorizons.includes(h)
                          ? 'bg-primary-600 text-white'
                          : 'bg-gray-200 text-gray-700'
                      }`}
                    >
                      {h}D
                    </button>
                  ))}
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('factorlab.nGroups')}</label>
                <select
                  value={nGroups}
                  onChange={(e) => setNGroups(Number(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value={5}>5</option>
                  <option value={10}>10</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('factorlab.rebalance')}</label>
                <select
                  value={rebalance}
                  onChange={(e) => setRebalance(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="daily">{t('factorlab.daily')}</option>
                  <option value="monthly">{t('factorlab.monthly')}</option>
                </select>
              </div>
              <label className="flex items-center">
                <input
                  type="checkbox"
                  checked={longShort}
                  onChange={(e) => setLongShort(e.target.checked)}
                  className="mr-2"
                />
                <span className="text-sm text-gray-700">{t('factorlab.enableLongShort')}</span>
              </label>
            </div>
          </div>

          {/* Cleaning Config */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('factorlab.factorCleaning')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('factorlab.missingValues')}</label>
                <select
                  value={missingMethod}
                  onChange={(e) => setMissingMethod(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="drop">{t('factorlab.drop')}</option>
                  <option value="median">{t('factorlab.medianFill')}</option>
                  <option value="mean">{t('factorlab.meanFill')}</option>
                </select>
              </div>
              <div>
                <label className="flex items-center">
                  <input
                    type="checkbox"
                    checked={winsorizeEnabled}
                    onChange={(e) => setWinsorizeEnabled(e.target.checked)}
                    className="mr-2"
                  />
                  <span className="text-sm text-gray-700">{t('factorlab.enableWinsorize')}</span>
                </label>
                {winsorizeEnabled && (
                  <select
                    value={winsorizeMethod}
                    onChange={(e) => setWinsorizeMethod(e.target.value)}
                    className="w-full mt-2 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  >
                    <option value="quantile">{t('factorlab.quantile')}</option>
                    <option value="mad">{t('factorlab.mad')}</option>
                  </select>
                )}
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('factorlab.standardize')}</label>
                <select
                  value={standardize}
                  onChange={(e) => setStandardize(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="zscore">Z-Score</option>
                  <option value="rank">Rank百分比</option>
                  <option value="none">{t('factorlab.noStandardize')}</option>
                </select>
              </div>
            </div>
          </div>

          {/* Run Button */}
          <div className="lg:col-span-2">
            <button
              onClick={handleRunAnalysis}
              disabled={loading || selectedFactors.length === 0 || selectedHorizons.length === 0}
              className="w-full px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 font-medium"
            >
              {loading ? t('common.running') : t('factorlab.runFactorAnalysis')}
            </button>
            {loading && (
              <div className="mt-4 bg-blue-50 p-4 rounded-lg">
                <p className="text-blue-800">{t('factorlab.executing')}</p>
                <div className="mt-2 text-sm text-blue-600">
                  Fetching data → Computing factors → Cleaning → IC Analysis → Group Backtest
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      {/* Empty State */}
      {!result && !loading && activeTab !== 'config' && (
        <div className="bg-white rounded-lg shadow-md p-12 text-center">
          <p className="text-gray-600 text-lg">
            {t('factorlab.emptyState')}
          </p>
        </div>
      )}

      {/* Overview Tab */}
      {activeTab === 'overview' && result && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('factorlab.runId')}</p>
              <p className="font-mono text-sm">{result.run_id}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('factorlab.dataRange')}</p>
              <p className="font-semibold">{result.summary.start_date} ~ {result.summary.end_date}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('factorlab.stockCount')}</p>
              <p className="font-semibold">{result.summary.n_symbols_used} / {result.summary.n_symbols_requested}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('factorlab.validDates')}</p>
              <p className="font-semibold">{result.summary.n_dates}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('factorlab.factorCount')}</p>
              <p className="font-semibold">{result.summary.n_factors}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">Horizon</p>
              <p className="font-semibold">{result.summary.horizons.join(', ')}天</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('factorlab.skippedStocks')}</p>
              <p className="font-semibold">{result.summary.skipped_symbols.length}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('factorlab.qualityWarnings')}</p>
              <p className="font-semibold">{result.quality_warnings.length}</p>
            </div>
          </div>

          {result.summary.skipped_symbols.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <p className="font-medium text-yellow-800 mb-2">{t('factorlab.skippedStocks')}:</p>
              <ul className="text-sm text-yellow-700">
                {result.summary.skipped_symbols.map((s, i) => (
                  <li key={i}>{s.symbol}: {s.reason}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* IC Analysis Tab */}
      {activeTab === 'ic' && result && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold mb-4">{t('factorlab.icSummary')}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="px-4 py-2 text-left">{t('factorlab.factor')}</th>
                    <th className="px-4 py-2 text-left">Horizon</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.icMean')}</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.icStd')}</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.icir')}</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.icTStat')}</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.icPosPct')}</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.rankIc')}</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.rankIcir')}</th>
                    <th className="px-4 py-2 text-right">{t('factorlab.nDates')}</th>
                  </tr>
                </thead>
                <tbody>
                  {result.ic_summary.map((item, i) => (
                    <tr key={i} className="border-t">
                      <td className="px-4 py-2">{item.factor_name}</td>
                      <td className="px-4 py-2">{item.horizon}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.ic_mean, 4)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.ic_std, 4)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.ic_ir, 2)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.ic_t_stat, 2)}</td>
                      <td className="px-4 py-2 text-right">{formatPercent(item.ic_positive_ratio)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.rank_ic_mean, 4)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.rank_ic_ir, 2)}</td>
                      <td className="px-4 py-2 text-right">{item.n_dates}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold mb-4">{t('factorlab.icTimeSeries')}</h3>
            <div className="h-64 bg-gray-50 rounded flex items-center justify-center">
              <p className="text-gray-500">{t('factorlab.icChartPlaceholder')}</p>
            </div>
            <p className="text-sm text-gray-600 mt-2">
              {t('factorlab.icExplanation')}
            </p>
          </div>
        </div>
      )}

      {/* Group Backtest Tab */}
      {activeTab === 'backtest' && result && (
        <div className="space-y-6">
          {result.group_backtest.map((bt, idx) => (
            <div key={idx} className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-semibold mb-4">
                {bt.factor_name} - {bt.horizon} ({bt.n_groups}组, {bt.rebalance})
              </h3>

              <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mb-4">
                {bt.group_returns.map((g) => (
                  <div key={g.group_id} className="bg-gray-50 rounded p-3">
                    <p className="text-sm text-gray-600">Group {g.group_id}</p>
                    <p className="font-semibold">{formatPercent(g.annualized_return)}</p>
                    <p className="text-xs text-gray-500">Sharpe: {formatNumber(g.sharpe, 2)}</p>
                  </div>
                ))}
              </div>

              {bt.long_short && (
                <div className="bg-primary-50 rounded p-4 mb-4">
                  <h4 className="font-medium text-primary-800 mb-2">{t('factorlab.longShortCombo')}</h4>
                  <div className="grid grid-cols-3 gap-4 text-sm">
                    <div>
                      <p className="text-gray-600">{t('factorlab.annualReturn')}</p>
                      <p className="font-semibold">{formatPercent(bt.long_short.annualized_return)}</p>
                    </div>
                    <div>
                      <p className="text-gray-600">Sharpe</p>
                      <p className="font-semibold">{formatNumber(bt.long_short.sharpe, 2)}</p>
                    </div>
                    <div>
                      <p className="text-gray-600">{t('factorlab.drawdown')}</p>
                      <p className="font-semibold">{formatPercent(bt.long_short.max_drawdown)}</p>
                    </div>
                  </div>
                </div>
              )}

              <div className="h-48 bg-gray-50 rounded flex items-center justify-center">
                <p className="text-gray-500">{t('factorlab.groupChartPlaceholder')}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Factor Distribution Tab */}
      {activeTab === 'distribution' && result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">{t('factorlab.factorDistribution')}</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {result.factor_distribution.map((fd) => (
              <div key={fd.factor_name} className="border rounded-lg p-4">
                <h4 className="font-medium mb-2">{fd.factor_name}</h4>
                <div className="grid grid-cols-2 gap-2 text-sm">
                  <div>
                    <p className="text-gray-600">{t('factorlab.mean')}</p>
                    <p className="font-mono">{formatNumber(fd.mean)}</p>
                  </div>
                  <div>
                    <p className="text-gray-600">{t('factorlab.std')}</p>
                    <p className="font-mono">{formatNumber(fd.std)}</p>
                  </div>
                  <div>
                    <p className="text-gray-600">{t('factorlab.min')}</p>
                    <p className="font-mono">{formatNumber(fd.min)}</p>
                  </div>
                  <div>
                    <p className="text-gray-600">{t('factorlab.max')}</p>
                    <p className="font-mono">{formatNumber(fd.max)}</p>
                  </div>
                  <div>
                    <p className="text-gray-600">{t('factorlab.skew')}</p>
                    <p className="font-mono">{formatNumber(fd.skew)}</p>
                  </div>
                  <div>
                    <p className="text-gray-600">{t('factorlab.valid')}</p>
                    <p className="font-mono">{fd.n_valid}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Data Quality Tab */}
      {activeTab === 'quality' && result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">{t('factorlab.dataQuality')}</h3>
          {result.quality_warnings.length > 0 ? (
            <div className="space-y-2">
              {result.quality_warnings.map((w, i) => (
                <div key={i} className="bg-yellow-50 border border-yellow-200 rounded p-3">
                  <p className="text-yellow-800">{w}</p>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-green-600">{t('factorlab.noQualityWarnings')}</p>
          )}
        </div>
      )}

      {/* Report Tab */}
      {activeTab === 'report' && result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">{t('factorlab.report')}</h3>
          <button className="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700">
            {t('factorlab.generateFactorReport')}
          </button>
          <p className="text-sm text-gray-600 mt-2">
            {t('factorlab.generateFactorReport')}
          </p>
        </div>
      )}

      {/* Risk Disclaimer */}
      <div className="mt-8 bg-gray-50 rounded-lg p-4 text-sm text-gray-600">
        <p className="font-medium mb-1">{t('factorlab.riskDisclaimer')}</p>
        <p>
          {t('factorlab.riskDisclaimerText')}
        </p>
      </div>
    </div>
  )
}
