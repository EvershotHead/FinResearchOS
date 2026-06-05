'use client'

import { useState, useEffect } from 'react'
import { dataApi } from '@/lib/api'
import { useTranslation } from '@/lib/i18n'

interface DataSource {
  name: string
  type: string
  available: boolean
  description: string
}

interface SampleData {
  symbol: string
  filename: string
  size: number
  path: string
}

export default function DataSources() {
  const { t } = useTranslation()
  const [sources, setSources] = useState<DataSource[]>([])
  const [samples, setSamples] = useState<SampleData[]>([])
  const [uploadFile, setUploadFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState<{ type: 'success' | 'error'; text: string } | null>(null)
  const [qualityResult, setQualityResult] = useState<any>(null)

  useEffect(() => {
    loadDataSources()
    loadSamples()
  }, [])

  const loadDataSources = async () => {
    try {
      const response = await dataApi.listSources()
      setSources(response.data.sources)
    } catch (err) {
      console.error('Failed to load data sources:', err)
    }
  }

  const loadSamples = async () => {
    try {
      const response = await dataApi.listSamples()
      setSamples(response.data.samples)
    } catch (err) {
      console.error('Failed to load samples:', err)
    }
  }

  const handleUpload = async () => {
    if (!uploadFile) return

    setUploading(true)
    setMessage(null)

    try {
      const response = await dataApi.uploadCSV(uploadFile)
      setMessage({
        type: 'success',
        text: `Successfully uploaded ${response.data.symbol} with ${response.data.rows} rows`
      })
      loadSamples()
      setUploadFile(null)
    } catch (err: any) {
      setMessage({
        type: 'error',
        text: err.response?.data?.detail || t('dataSources.uploadFailed')
      })
    } finally {
      setUploading(false)
    }
  }

  const handleCheckQuality = async (symbol: string) => {
    try {
      const response = await dataApi.getDataQuality(symbol)
      setQualityResult(response.data)
    } catch (err: any) {
      setMessage({
        type: 'error',
        text: err.response?.data?.detail || t('dataSources.qualityCheckFailed')
      })
    }
  }

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold text-gray-900 mb-8">{t('dataSources.title')}</h1>

      {/* Message Display */}
      {message && (
        <div className={`p-4 rounded-lg mb-6 ${
          message.type === 'success' ? 'bg-green-50 text-green-800' : 'bg-red-50 text-red-800'
        }`}>
          {message.text}
          <button onClick={() => setMessage(null)} className="ml-4 underline">{t('dataSources.dismiss')}</button>
        </div>
      )}

      {/* Available Data Sources */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('dataSources.availableSources')}</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {sources.map((source) => (
            <div key={source.name} className="border rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <h3 className="font-medium">{source.name}</h3>
                <span className={`px-2 py-1 text-xs rounded ${
                  source.available ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {source.available ? t('common.available') : t('common.unavailable')}
                </span>
              </div>
              <p className="text-sm text-gray-600">{source.description}</p>
            </div>
          ))}
        </div>
      </div>

      {/* CSV Upload */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('dataSources.uploadCsv')}</h2>
        <p className="text-gray-600 mb-4">
          {t('dataSources.uploadDesc')}
        </p>
        <div className="flex items-center gap-4">
          <input
            type="file"
            accept=".csv"
            onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
            className="flex-1"
          />
          <button
            onClick={handleUpload}
            disabled={!uploadFile || uploading}
            className="px-6 py-2 bg-primary-600 text-white rounded-md hover:bg-primary-700 disabled:opacity-50"
          >
            {uploading ? t('dataSources.uploading') : t('common.submit')}
          </button>
        </div>
      </div>

      {/* Sample Data */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-8">
        <h2 className="text-xl font-semibold mb-4">{t('dataSources.sampleData')}</h2>
        {samples.length === 0 ? (
          <p className="text-gray-600">{t('dataSources.noSampleData')}</p>
        ) : (
          <div className="space-y-3">
            {samples.map((sample) => (
              <div key={sample.symbol} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div>
                  <span className="font-medium">{sample.symbol}</span>
                  <span className="text-sm text-gray-500 ml-2">
                    ({(sample.size / 1024).toFixed(1)} KB)
                  </span>
                </div>
                <button
                  onClick={() => handleCheckQuality(sample.symbol)}
                  className="px-3 py-1 text-sm bg-gray-200 rounded hover:bg-gray-300"
                >
                  {t('dataSources.checkQuality')}
                </button>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Quality Result */}
      {qualityResult && (
        <div className="bg-white rounded-lg shadow-md p-6">
          <h2 className="text-xl font-semibold mb-4">{t('dataSources.dataQuality')}: {qualityResult.symbol}</h2>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-600">{t('dataSources.totalRows')}</p>
              <p className="font-semibold">{qualityResult.total_rows}</p>
            </div>
            <div>
              <p className="text-sm text-gray-600">{t('dataSources.validRows')}</p>
              <p className="font-semibold">{qualityResult.valid_rows}</p>
            </div>
            {qualityResult.date_range && (
              <>
                <div>
                  <p className="text-sm text-gray-600">{t('dataSources.dateRange')}</p>
                  <p className="font-semibold">
                    {qualityResult.date_range.start} to {qualityResult.date_range.end}
                  </p>
                </div>
              </>
            )}
          </div>
          {qualityResult.issues && qualityResult.issues.length > 0 && (
            <div className="mt-4">
              <p className="text-sm font-medium text-gray-700 mb-2">{t('dataSources.issues')}</p>
              <ul className="list-disc list-inside text-sm text-red-600">
                {qualityResult.issues.map((issue: string, i: number) => (
                  <li key={i}>{issue}</li>
                ))}
              </ul>
            </div>
          )}
          <button
            onClick={() => setQualityResult(null)}
            className="mt-4 text-sm text-gray-500 underline"
          >
            {t('common.close')}
          </button>
        </div>
      )}
    </div>
  )
}
