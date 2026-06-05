'use client'

import Link from 'next/link'
import { useTranslation } from '@/lib/i18n'

export function HomeContent() {
  const { t } = useTranslation()

  const cards = [
    { href: '/asset-terminal', title: t('home.assetTerminal.title'), desc: t('home.assetTerminal.desc') },
    { href: '/factorlab', title: t('home.factorlab.title'), desc: t('home.factorlab.desc') },
    { href: '/eventlab', title: t('home.eventlab.title'), desc: t('home.eventlab.desc') },
    { href: '/macrolab', title: t('home.macrolab.title'), desc: t('home.macrolab.desc') },
    { href: '/portfoliolab', title: t('home.portfoliolab.title'), desc: t('home.portfoliolab.desc') },
    { href: '/backtestlab', title: 'BacktestLab', desc: '策略回测 — 研究交易策略在历史样本中的表现。' },
    { href: '/data-sources', title: t('home.dataSources.title'), desc: t('home.dataSources.desc') },
    { href: '/settings', title: t('home.settings.title'), desc: t('home.settings.desc') },
  ]

  return (
    <div className="max-w-4xl mx-auto">
      <h1 className="text-4xl font-bold text-gray-900 mb-4">{t('home.title')}</h1>
      <p className="text-lg text-gray-600 mb-8">{t('home.subtitle')}</p>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {cards.map((card) => (
          <Link key={card.href} href={card.href} className="block">
            <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
              <h2 className="text-xl font-semibold text-gray-800 mb-2">{card.title}</h2>
              <p className="text-gray-600">{card.desc}</p>
            </div>
          </Link>
        ))}
      </div>
    </div>
  )
}
