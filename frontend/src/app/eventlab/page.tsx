'use client'

import { useState, useEffect } from 'react'
import api from '@/lib/api'
import { useTranslation } from '@/lib/i18n'

interface EventType {
  value: string
  label: string
  description: string
}

interface EventStudyResult {
  run_id: string
  status: string
  summary: {
    model: string
    benchmark_symbol: string
    estimation_window: number[]
    event_window: number[]
    n_events_requested: number
    n_events_used: number
    n_events_skipped: number
    n_symbols: number
    start_date: string
    end_date: string
  }
  aar_series: Array<{
    relative_day: number
    aar: number
    n_events: number
    std: number
    t_stat: number
    p_value: number
    significant_10pct: boolean
    significant_5pct: boolean
    significant_1pct: boolean
  }>
  caar_series: Array<{
    relative_day: number
    caar: number
    n_events: number
    t_stat: number
    p_value: number
  }>
  car_summary: Array<{
    window: string
    mean_car: number
    median_car: number
    std_car: number
    t_stat: number
    p_value: number
    n_events: number
    positive_ratio: number
    sign_test_p_value: number | null
    wilcoxon_p_value: number | null
  }>
  car_distribution: Array<{
    window: string
    mean: number
    std: number
    min: number
    max: number
    median: number
    positive_ratio: number
  }>
  event_level_results: Array<{
    event_id: string
    symbol: string
    event_date: string
    adjusted_event_date: string
    event_type: string
    industry: string | null
    car_windows: Record<string, number | null>
    status: string
  }>
  group_results: Array<{
    group_field: string
    group_value: string
    window: string
    n_events: number
    mean_car: number
    t_stat: number
    p_value: number
    positive_ratio: number
  }>
  quality_warnings: string[]
  skipped_events: Array<{
    event_id: string
    symbol: string
    event_date: string
    reason: string
  }>
}

export default function EventLab() {
  const { t } = useTranslation()
  const [activeTab, setActiveTab] = useState('config')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<EventStudyResult | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [eventTypes, setEventTypes] = useState<EventType[]>([])

  // Configuration state
  const [eventsSource, setEventsSource] = useState('sample')
  const [dataSource, setDataSource] = useState('sample')
  const [benchmarkSymbol, setBenchmarkSymbol] = useState('SAMPLE_INDEX')
  const [model, setModel] = useState('market_model')
  const [estimationWindowStart, setEstimationWindowStart] = useState(-120)
  const [estimationWindowEnd, setEstimationWindowEnd] = useState(-20)
  const [eventWindowStart, setEventWindowStart] = useState(-5)
  const [eventWindowEnd, setEventWindowEnd] = useState(5)
  const [eventDateAdjustment, setEventDateAdjustment] = useState('next_trading_day')
  const [minEstimationObs, setMinEstimationObs] = useState(30)
  const [overlapPolicy, setOverlapPolicy] = useState('keep_all')

  // CAR windows
  const [carWindows, setCarWindows] = useState([
    [-1, 1], [-3, 3], [-5, 5], [0, 1], [0, 3], [0, 5]
  ])

  // Group by fields
  const [groupBy, setGroupBy] = useState(['event_type', 'industry'])

  useEffect(() => {
    loadEventTypes()
  }, [])

  const loadEventTypes = async () => {
    try {
      const response = await api.get('/api/v1/events/types')
      setEventTypes(response.data.event_types)
    } catch (err) {
      console.error('Failed to load event types:', err)
    }
  }

  const handleRunStudy = async () => {
    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await api.post('/api/v1/events/run-study', {
        events_source: eventsSource,
        data_source: dataSource,
        benchmark_symbol: benchmarkSymbol,
        model: model,
        estimation_window: [estimationWindowStart, estimationWindowEnd],
        event_window: [eventWindowStart, eventWindowEnd],
        event_date_adjustment: eventDateAdjustment,
        min_estimation_obs: minEstimationObs,
        car_windows: carWindows,
        group_by: groupBy,
        overlap_policy: overlapPolicy,
      })

      setResult(response.data)
      setActiveTab('overview')
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Event study failed')
    } finally {
      setLoading(false)
    }
  }

  const formatPercent = (value: number | undefined | null) => {
    if (value === undefined || value === null) return 'N/A'
    return (value * 100).toFixed(2) + '%'
  }

  const formatNumber = (value: number | undefined | null, decimals = 4) => {
    if (value === undefined || value === null) return 'N/A'
    return value.toFixed(decimals)
  }

  const getSignificance = (pValue: number | undefined | null) => {
    if (pValue === undefined || pValue === null) return ''
    if (pValue < 0.01) return '***'
    if (pValue < 0.05) return '**'
    if (pValue < 0.1) return '*'
    return ''
  }

  return (
    <div className="max-w-7xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-2">{t('eventlab.title')}</h1>
      <p className="text-gray-600 mb-8">
        {t('eventlab.subtitle')}
      </p>

      {/* Tab Navigation */}
      <div className="flex space-x-1 mb-6 bg-gray-100 p-1 rounded-lg overflow-x-auto">
        {['config', 'overview', 'aar', 'car', 'distribution', 'groups', 'events', 'quality', 'report'].map((tab) => (
          <button
            key={tab}
            onClick={() => setActiveTab(tab)}
            className={`px-4 py-2 rounded-md text-sm font-medium transition-colors whitespace-nowrap ${
              activeTab === tab
                ? 'bg-white text-primary-600 shadow-sm'
                : 'text-gray-600 hover:text-gray-900'
            }`}
          >
            {tab === 'config' ? t('eventlab.config') :
             tab === 'overview' ? t('eventlab.overview') :
             tab === 'aar' ? t('eventlab.aarCaar') :
             tab === 'car' ? t('eventlab.carSummary') :
             tab === 'distribution' ? t('eventlab.carDistribution') :
             tab === 'groups' ? t('eventlab.groupAnalysis') :
             tab === 'events' ? t('eventlab.eventDetails') :
             tab === 'quality' ? t('eventlab.dataQuality') :
             t('eventlab.report')}
          </button>
        ))}
      </div>

      {/* Configuration Tab */}
      {activeTab === 'config' && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Data Source */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('eventlab.dataSourceConfig')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.eventSource')}</label>
                <select
                  value={eventsSource}
                  onChange={(e) => setEventsSource(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="sample">Sample Events</option>
                  <option value="upload">Upload CSV</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.priceDataSource')}</label>
                <select
                  value={dataSource}
                  onChange={(e) => setDataSource(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="sample">Sample</option>
                  <option value="csv">CSV</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.benchmarkIndex')}</label>
                <input
                  type="text"
                  value={benchmarkSymbol}
                  onChange={(e) => setBenchmarkSymbol(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
            </div>
          </div>

          {/* Model Selection */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('eventlab.modelConfig')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.eventStudyModel')}</label>
                <select
                  value={model}
                  onChange={(e) => setModel(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="mean_adjusted">Mean Adjusted Model</option>
                  <option value="market_adjusted">Market Adjusted Model</option>
                  <option value="market_model">Market Model</option>
                </select>
                <p className="text-xs text-gray-500 mt-1">
                  {model === 'mean_adjusted' ? t('eventlab.meanAdjustedDesc') :
                   model === 'market_adjusted' ? t('eventlab.marketAdjustedDesc') :
                   t('eventlab.marketModelDesc')}
                </p>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.minEstimationObs')}</label>
                <input
                  type="number"
                  value={minEstimationObs}
                  onChange={(e) => setMinEstimationObs(Number(e.target.value))}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                />
              </div>
            </div>
          </div>

          {/* Window Settings */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('eventlab.windowSettings')}</h2>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.estimationWindowStart')}</label>
                  <input
                    type="number"
                    value={estimationWindowStart}
                    onChange={(e) => setEstimationWindowStart(Number(e.target.value))}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.estimationWindowEnd')}</label>
                  <input
                    type="number"
                    value={estimationWindowEnd}
                    onChange={(e) => setEstimationWindowEnd(Number(e.target.value))}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.eventWindowStart')}</label>
                  <input
                    type="number"
                    value={eventWindowStart}
                    onChange={(e) => setEventWindowStart(Number(e.target.value))}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.eventWindowEnd')}</label>
                  <input
                    type="number"
                    value={eventWindowEnd}
                    onChange={(e) => setEventWindowEnd(Number(e.target.value))}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.eventDateAdjustment')}</label>
                <select
                  value={eventDateAdjustment}
                  onChange={(e) => setEventDateAdjustment(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="next_trading_day">{t('eventlab.nextTradingDay')}</option>
                  <option value="previous_trading_day">{t('eventlab.previousTradingDay')}</option>
                  <option value="nearest_trading_day">{t('eventlab.nearestTradingDay')}</option>
                  <option value="drop_non_trading_day">{t('eventlab.dropNonTradingDay')}</option>
                </select>
              </div>
            </div>
          </div>

          {/* Additional Settings */}
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold mb-4">{t('eventlab.otherSettings')}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">{t('eventlab.overlapPolicy')}</label>
                <select
                  value={overlapPolicy}
                  onChange={(e) => setOverlapPolicy(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
                >
                  <option value="keep_all">{t('eventlab.keepAll')}</option>
                  <option value="drop_later">{t('eventlab.dropLater')}</option>
                  <option value="drop_both">{t('eventlab.dropBoth')}</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">{t('eventlab.groupByFields')}</label>
                <div className="space-y-2">
                  {['event_type', 'industry', 'market_cap_group', 'year', 'source'].map((field) => (
                    <label key={field} className="flex items-center">
                      <input
                        type="checkbox"
                        checked={groupBy.includes(field)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setGroupBy([...groupBy, field])
                          } else {
                            setGroupBy(groupBy.filter(f => f !== field))
                          }
                        }}
                        className="mr-2"
                      />
                      <span className="text-sm text-gray-700">{field}</span>
                    </label>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Run Button */}
          <div className="lg:col-span-2">
            <button
              onClick={handleRunStudy}
              disabled={loading}
              className="w-full px-6 py-3 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 font-medium"
            >
              {loading ? t('common.running') : t('eventlab.runEventStudy')}
            </button>
            {loading && (
              <div className="mt-4 bg-blue-50 p-4 rounded-lg">
                <p className="text-blue-800">{t('eventlab.executing')}</p>
                <div className="mt-2 text-sm text-blue-600">
                  Loading events → Validating → Loading prices → Aligning dates → Estimating model → Calculating AR → CAR/AAR/CAAR → Significance tests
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
            {t('eventlab.emptyState')}
          </p>
        </div>
      )}

      {/* Overview Tab */}
      {activeTab === 'overview' && result && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.runId')}</p>
              <p className="font-mono text-sm">{result.run_id}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.model')}</p>
              <p className="font-semibold">{result.summary.model}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.benchmark')}</p>
              <p className="font-semibold">{result.summary.benchmark_symbol}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.estimationWindow')}</p>
              <p className="font-semibold">[{result.summary.estimation_window.join(', ')}]</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.eventWindow')}</p>
              <p className="font-semibold">[{result.summary.event_window.join(', ')}]</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.totalEvents')}</p>
              <p className="font-semibold">{result.summary.n_events_requested}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.validEvents')}</p>
              <p className="font-semibold text-green-600">{result.summary.n_events_used}</p>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <p className="text-sm text-gray-600">{t('eventlab.skippedEvents')}</p>
              <p className="font-semibold text-red-600">{result.summary.n_events_skipped}</p>
            </div>
          </div>

          {result.quality_warnings.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <p className="font-medium text-yellow-800 mb-2">{t('eventlab.qualityWarnings')}</p>
              <ul className="text-sm text-yellow-700">
                {result.quality_warnings.map((w, i) => (
                  <li key={i}>{w}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {/* AAR/CAAR Tab */}
      {activeTab === 'aar' && result && (
        <div className="space-y-6">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold mb-4">{t('eventlab.aarTimeSeries')}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="px-4 py-2 text-left">{t('eventlab.relativeTradingDay')}</th>
                    <th className="px-4 py-2 text-right">AAR</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.tStatistic')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.pValue')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.significance')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.eventCount')}</th>
                  </tr>
                </thead>
                <tbody>
                  {result.aar_series.map((item, i) => (
                    <tr key={i} className={`border-t ${item.relative_day === 0 ? 'bg-blue-50' : ''}`}>
                      <td className="px-4 py-2 font-medium">{item.relative_day}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.aar)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.t_stat, 2)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.p_value)}</td>
                      <td className="px-4 py-2 text-right text-red-600">{getSignificance(item.p_value)}</td>
                      <td className="px-4 py-2 text-right">{item.n_events}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-sm text-gray-600 mt-4">
              {t('eventlab.aarExplanation')}
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h3 className="text-lg font-semibold mb-4">{t('eventlab.caarTimeSeries')}</h3>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="px-4 py-2 text-left">{t('eventlab.relativeTradingDay')}</th>
                    <th className="px-4 py-2 text-right">CAAR</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.tStatistic')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.pValue')}</th>
                  </tr>
                </thead>
                <tbody>
                  {result.caar_series.map((item, i) => (
                    <tr key={i} className={`border-t ${item.relative_day === 0 ? 'bg-blue-50' : ''}`}>
                      <td className="px-4 py-2 font-medium">{item.relative_day}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.caar)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.t_stat, 2)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.p_value)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-sm text-gray-600 mt-4">
              {t('eventlab.caarExplanation')}
            </p>
          </div>
        </div>
      )}

      {/* CAR Summary Tab */}
      {activeTab === 'car' && result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">{t('eventlab.carWindowAnalysis')}</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50">
                  <th className="px-4 py-2 text-left">{t('eventlab.window')}</th>
                  <th className="px-4 py-2 text-right">{t('eventlab.meanCar')}</th>
                  <th className="px-4 py-2 text-right">{t('eventlab.medianCar')}</th>
                  <th className="px-4 py-2 text-right">{t('eventlab.standardDeviation')}</th>
                  <th className="px-4 py-2 text-right">{t('eventlab.tStatistic')}</th>
                  <th className="px-4 py-2 text-right">{t('eventlab.pValue')}</th>
                  <th className="px-4 py-2 text-right">{t('eventlab.positiveRatio')}</th>
                  <th className="px-4 py-2 text-right">{t('eventlab.eventCount')}</th>
                </tr>
              </thead>
              <tbody>
                {result.car_summary.map((item, i) => (
                  <tr key={i} className="border-t">
                    <td className="px-4 py-2 font-medium">{item.window}</td>
                    <td className="px-4 py-2 text-right">{formatNumber(item.mean_car)}</td>
                    <td className="px-4 py-2 text-right">{formatNumber(item.median_car)}</td>
                    <td className="px-4 py-2 text-right">{formatNumber(item.std_car)}</td>
                    <td className="px-4 py-2 text-right">{formatNumber(item.t_stat, 2)}</td>
                    <td className="px-4 py-2 text-right">{formatNumber(item.p_value)}</td>
                    <td className="px-4 py-2 text-right">{formatPercent(item.positive_ratio)}</td>
                    <td className="px-4 py-2 text-right">{item.n_events}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-sm text-gray-600 mt-4">
            {t('eventlab.carExplanation')}
          </p>
        </div>
      )}

      {/* CAR Distribution Tab */}
      {activeTab === 'distribution' && result && (
        <div className="space-y-6">
          {result.car_distribution.map((dist, i) => (
            <div key={i} className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-semibold mb-4">{t('eventlab.carDistTitle')}: {dist.window}</h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <p className="text-sm text-gray-600">{t('eventlab.meanLabel')}</p>
                  <p className="font-semibold">{formatNumber(dist.mean)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">{t('eventlab.stdLabel')}</p>
                  <p className="font-semibold">{formatNumber(dist.std)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">{t('eventlab.minLabel')}</p>
                  <p className="font-semibold">{formatNumber(dist.min)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">{t('eventlab.maxLabel')}</p>
                  <p className="font-semibold">{formatNumber(dist.max)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">{t('eventlab.medianLabel')}</p>
                  <p className="font-semibold">{formatNumber(dist.median)}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-600">{t('eventlab.positiveCarRatio')}</p>
                  <p className="font-semibold">{formatPercent(dist.positive_ratio)}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Group Analysis Tab */}
      {activeTab === 'groups' && result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">{t('eventlab.groupHeterogeneity')}</h3>
          {result.group_results.length > 0 ? (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="bg-gray-50">
                    <th className="px-4 py-2 text-left">{t('eventlab.groupField')}</th>
                    <th className="px-4 py-2 text-left">{t('eventlab.groupValue')}</th>
                    <th className="px-4 py-2 text-left">{t('eventlab.window')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.eventCount')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.meanCar')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.tStatistic')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.pValue')}</th>
                    <th className="px-4 py-2 text-right">{t('eventlab.positiveRatio')}</th>
                  </tr>
                </thead>
                <tbody>
                  {result.group_results.map((item, i) => (
                    <tr key={i} className="border-t">
                      <td className="px-4 py-2">{item.group_field}</td>
                      <td className="px-4 py-2 font-medium">{item.group_value}</td>
                      <td className="px-4 py-2">{item.window}</td>
                      <td className="px-4 py-2 text-right">{item.n_events}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.mean_car)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.t_stat, 2)}</td>
                      <td className="px-4 py-2 text-right">{formatNumber(item.p_value)}</td>
                      <td className="px-4 py-2 text-right">{formatPercent(item.positive_ratio)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <p className="text-gray-600">{t('eventlab.noGroupData')}</p>
          )}
        </div>
      )}

      {/* Event Details Tab */}
      {activeTab === 'events' && result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">{t('eventlab.eventLevelResults')}</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="bg-gray-50">
                  <th className="px-4 py-2 text-left">{t('eventlab.eventId')}</th>
                  <th className="px-4 py-2 text-left">{t('eventlab.stock')}</th>
                  <th className="px-4 py-2 text-left">{t('eventlab.eventDate')}</th>
                  <th className="px-4 py-2 text-left">{t('eventlab.adjustedDate')}</th>
                  <th className="px-4 py-2 text-left">{t('eventlab.eventType')}</th>
                  <th className="px-4 py-2 text-left">{t('eventlab.industry')}</th>
                  <th className="px-4 py-2 text-right">CAR[-1,1]</th>
                  <th className="px-4 py-2 text-right">CAR[-5,5]</th>
                </tr>
              </thead>
              <tbody>
                {result.event_level_results.slice(0, 50).map((item, i) => (
                  <tr key={i} className="border-t">
                    <td className="px-4 py-2 font-mono text-xs">{item.event_id}</td>
                    <td className="px-4 py-2">{item.symbol}</td>
                    <td className="px-4 py-2">{item.event_date}</td>
                    <td className="px-4 py-2">{item.adjusted_event_date}</td>
                    <td className="px-4 py-2">{item.event_type}</td>
                    <td className="px-4 py-2">{item.industry || 'N/A'}</td>
                    <td className="px-4 py-2 text-right">{formatNumber(item.car_windows?.['car_-1_1'])}</td>
                    <td className="px-4 py-2 text-right">{formatNumber(item.car_windows?.['car_-5_5'])}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {result.event_level_results.length > 50 && (
            <p className="text-sm text-gray-600 mt-2">
              {t('eventlab.showingFirst50').replace('{count}', String(result.event_level_results.length))}
            </p>
          )}
        </div>
      )}

      {/* Data Quality Tab */}
      {activeTab === 'quality' && result && (
        <div className="space-y-6">
          {result.skipped_events.length > 0 && (
            <div className="bg-white rounded-lg shadow-md p-6">
              <h3 className="text-lg font-semibold mb-4">{t('eventlab.skippedEventsTitle')}</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="bg-gray-50">
                      <th className="px-4 py-2 text-left">{t('eventlab.eventId')}</th>
                      <th className="px-4 py-2 text-left">{t('eventlab.stock')}</th>
                      <th className="px-4 py-2 text-left">{t('eventlab.eventDate')}</th>
                      <th className="px-4 py-2 text-left">{t('eventlab.reason')}</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.skipped_events.map((item, i) => (
                      <tr key={i} className="border-t">
                        <td className="px-4 py-2 font-mono text-xs">{item.event_id}</td>
                        <td className="px-4 py-2">{item.symbol}</td>
                        <td className="px-4 py-2">{item.event_date}</td>
                        <td className="px-4 py-2 text-red-600">{item.reason}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {result.quality_warnings.length > 0 && (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <p className="font-medium text-yellow-800 mb-2">{t('eventlab.qualityWarnings')}</p>
              <ul className="text-sm text-yellow-700">
                {result.quality_warnings.map((w, i) => (
                  <li key={i}>{w}</li>
                ))}
              </ul>
            </div>
          )}

          {result.skipped_events.length === 0 && result.quality_warnings.length === 0 && (
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <p className="text-green-800">{t('eventlab.noQualityIssues')}</p>
            </div>
          )}
        </div>
      )}

      {/* Report Tab */}
      {activeTab === 'report' && result && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h3 className="text-lg font-semibold mb-4">{t('eventlab.eventStudyReport')}</h3>
          <button
            onClick={async () => {
              try {
                const response = await api.post(`/api/v1/events/runs/${result.run_id}/report`)
                alert('Report generated: ' + response.data.file_path)
              } catch (err) {
                alert('Failed to generate report')
              }
            }}
            className="px-4 py-2 bg-primary-600 text-white rounded hover:bg-primary-700"
          >
            {t('eventlab.generateReport')}
          </button>
          <p className="text-sm text-gray-600 mt-2">
            {t('eventlab.generateReport')}
          </p>
        </div>
      )}

      {/* Risk Disclaimer */}
      <div className="mt-8 bg-gray-50 rounded-lg p-4 text-sm text-gray-600">
        <p className="font-medium mb-1">{t('eventlab.riskDisclaimer')}</p>
        <p>
          {t('eventlab.riskDisclaimerText')}
        </p>
      </div>
    </div>
  )
}
