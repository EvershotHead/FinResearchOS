'use client'

import { useState, useEffect } from 'react'
import { analysisApi, dataApi } from '@/lib/api'
import { useTranslation } from '@/lib/i18n'

interface AnalysisResult {
  symbol: string
  start_date: string
  end_date: string
  trading_days: number
  total_return: number
  annualized_return: number
  annualized_volatility: number
  max_drawdown: number
  max_drawdown_duration: number
  sharpe_ratio: number
  sortino_ratio: number
  calmar_ratio: number
  var_95: number
  var_99: number
  cvar_95: number
  cvar_99: number
}

export default function AssetTerminal() {
  const { t } = useTranslation()
  const [symbol, setSymbol] = useState('sample_ohlcv')
  const [startDate, setStartDate] = useState('2023-01-03')
  const [endDate, setEndDate] = useState('2024-03-15')
  const [source, setSource] = useState('csv')
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [report, setReport] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleAnalyze = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await analysisApi.analyzeAsset({
        symbol,
        start_date: startDate,
        end_date: endDate,
        source,
      })
      setResult(response.data.result)
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  const handleGenerateReport = async () => {
    setLoading(true)
    setError(null)
    try {
      const response = await analysisApi.generateReport({
        symbol,
        start_date: startDate,
        end_date: endDate,
        source,
        format: 'markdown',
      })
      setReport(response.data.report)
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Report generation failed')
    } finally {
      setLoading(false)
    }
  }

  const formatPercent = (value: number) => {
    return (value * 100).toFixed(2) + '%'
  }

  const formatRatio = (value: number) => {
    return value.toFixed(2)
  }

  return (
    <div className="max-w-6xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">{t('assetTerminal.title')}</h1>

      {/* Input Form */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('assetTerminal.analysisParams')}</h2>
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">{t('assetTerminal.symbol')}</label>
            <input
              type="text"
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
              placeholder={t('assetTerminal.symbolPlaceholder')}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">{t('assetTerminal.startDate')}</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">{t('assetTerminal.endDate')}</label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">{t('assetTerminal.dataSource')}</label>
            <select
              value={source}
              onChange={(e) => setSource(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="csv">CSV</option>
              <option value="tushare">Tushare</option>
              <option value="akshare">AKShare</option>
            </select>
          </div>
        </div>
        <div className="mt-4 flex gap-4">
          <button
            onClick={handleAnalyze}
            disabled={loading}
            className="px-6 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
          >
            {loading ? t('assetTerminal.analyzing') : t('common.analyze')}
          </button>
          <button
            onClick={handleGenerateReport}
            disabled={loading}
            className="px-6 py-2 bg-gray-600 text-white rounded-md hover:bg-gray-700 disabled:opacity-50"
          >
            {t('assetTerminal.generateReport')}
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8">
          <p className="text-red-800">{error}</p>
        </div>
      )}

      {/* Results Display */}
      {result && (
        <div className="bg-white rounded-lg shadow-md p-6 mb-8">
          <h2 className="text-xl font-semibold mb-6">{t('assetTerminal.analysisResults')}: {result.symbol}</h2>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Return Metrics */}
            <div>
              <h3 className="text-lg font-medium text-gray-800 mb-3">{t('assetTerminal.returnMetrics')}</h3>
              <table className="w-full">
                <tbody>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.totalReturn')}</td>
                    <td className="py-2 text-right font-semibold">{formatPercent(result.total_return)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.annualizedReturn')}</td>
                    <td className="py-2 text-right font-semibold">{formatPercent(result.annualized_return)}</td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Risk Metrics */}
            <div>
              <h3 className="text-lg font-medium text-gray-800 mb-3">{t('assetTerminal.riskMetrics')}</h3>
              <table className="w-full">
                <tbody>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.annualizedVolatility')}</td>
                    <td className="py-2 text-right font-semibold">{formatPercent(result.annualized_volatility)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.maxDrawdown')}</td>
                    <td className="py-2 text-right font-semibold text-red-600">{formatPercent(result.max_drawdown)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.maxDrawdownDuration')}</td>
                    <td className="py-2 text-right font-semibold">{result.max_drawdown_duration} {t('assetTerminal.tradingDays')}</td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Risk-Adjusted Metrics */}
            <div>
              <h3 className="text-lg font-medium text-gray-800 mb-3">{t('assetTerminal.riskAdjustedMetrics')}</h3>
              <table className="w-full">
                <tbody>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.sharpeRatio')}</td>
                    <td className="py-2 text-right font-semibold">{formatRatio(result.sharpe_ratio)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.sortinoRatio')}</td>
                    <td className="py-2 text-right font-semibold">{formatRatio(result.sortino_ratio)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.calmarRatio')}</td>
                    <td className="py-2 text-right font-semibold">{formatRatio(result.calmar_ratio)}</td>
                  </tr>
                </tbody>
              </table>
            </div>

            {/* Value at Risk */}
            <div>
              <h3 className="text-lg font-medium text-gray-800 mb-3">{t('assetTerminal.valueAtRisk')}</h3>
              <table className="w-full">
                <tbody>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.var95')}</td>
                    <td className="py-2 text-right font-semibold text-red-600">{formatPercent(result.var_95)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.var99')}</td>
                    <td className="py-2 text-right font-semibold text-red-600">{formatPercent(result.var_99)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.cvar95')}</td>
                    <td className="py-2 text-right font-semibold text-red-600">{formatPercent(result.cvar_95)}</td>
                  </tr>
                  <tr className="border-b">
                    <td className="py-2 text-gray-600">{t('assetTerminal.cvar99')}</td>
                    <td className="py-2 text-right font-semibold text-red-600">{formatPercent(result.cvar_99)}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div className="mt-4 text-sm text-gray-500">
            {t('assetTerminal.period')}: {result.start_date} - {result.end_date} | {t('assetTerminal.tradingDays')}: {result.trading_days}
          </div>
        </div>
      )}

      {/* Report Display */}
      {report && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4">{t('assetTerminal.analysisReport')}</h2>
          <pre className="whitespace-pre-wrap font-mono text-sm bg-gray-50 p-4 rounded-lg overflow-auto max-h-96">
            {report}
          </pre>
        </div>
      )}
    </div>
  )
}
