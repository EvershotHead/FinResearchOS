'use client'

import { useState, useEffect } from 'react'
import { useTranslation } from '@/lib/i18n'

const API_BASE = process.env.NEXT_PUBLIC_API_URL || ''

interface HelpDoc {
  doc_id: string
  title: string
  description: string
  category: string
}

export default function HelpPage() {
  const [docs, setDocs] = useState<HelpDoc[]>([])
  const [loading, setLoading] = useState(true)
  const [selectedDoc, setSelectedDoc] = useState<string | null>(null)
  const [docContent, setDocContent] = useState('')

  const { t } = useTranslation()

  useEffect(() => {
    fetchDocs()
  }, [])

  const fetchDocs = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${API_BASE}/api/v1/portal/help`)
      const data = await res.json()
      setDocs(data.docs || [])
    } catch (e) {
      console.error('Failed to fetch docs:', e)
    } finally {
      setLoading(false)
    }
  }

  const loadDoc = async (docId: string) => {
    setSelectedDoc(docId)
    try {
      const res = await fetch(`${API_BASE}/api/v1/portal/help/${docId}`)
      const data = await res.json()
      setDocContent(data.content || t('help.noContent'))
    } catch (e) {
      setDocContent(t('help.loadFailed'))
    }
  }

  const groupedDocs = docs.reduce((acc, doc) => {
    if (!acc[doc.category]) acc[doc.category] = []
    acc[doc.category].push(doc)
    return acc
  }, {} as Record<string, HelpDoc[]>)

  if (loading) return <div className="flex items-center justify-center h-screen text-gray-500">{t('common.loading')}</div>

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-6">
        <a href="/portal" className="text-blue-500 hover:underline text-sm">{t('common.backToPortal')}</a>
        <h1 className="text-3xl font-bold mt-2">{t('help.title')}</h1>
        <p className="text-gray-500 mt-1">{t('help.subtitle')}</p>
      </div>

      <div className="grid grid-cols-4 gap-6">
        {/* Doc List */}
        <div className="space-y-4">
          {Object.entries(groupedDocs).map(([category, catDocs]) => (
            <div key={category} className="bg-white rounded-lg shadow p-4">
              <h3 className="font-semibold text-sm mb-2">{category}</h3>
              <div className="space-y-1">
                {catDocs.map(doc => (
                  <button key={doc.doc_id} onClick={() => loadDoc(doc.doc_id)} className={`block w-full text-left px-2 py-1 text-sm rounded ${selectedDoc === doc.doc_id ? 'bg-blue-50 text-blue-600' : 'hover:bg-gray-50'}`}>
                    {doc.title}
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>

        {/* Doc Content */}
        <div className="col-span-3 bg-white rounded-lg shadow p-6">
          {selectedDoc ? (
            <div>
              <h2 className="text-xl font-bold mb-4">{docs.find(d => d.doc_id === selectedDoc)?.title}</h2>
              <div className="prose max-w-none">
                <pre className="whitespace-pre-wrap text-sm bg-gray-50 p-4 rounded max-h-[600px] overflow-y-auto">{docContent}</pre>
              </div>
            </div>
          ) : (
            <div className="text-center py-12 text-gray-500">
              <p className="text-lg mb-2">{t('help.selectDoc')}</p>
              <p className="text-sm">{t('help.orSearch')}</p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
