'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { clsx } from 'clsx'
import { useTranslation } from '@/lib/i18n'

export function Navigation() {
  const pathname = usePathname()
  const { t } = useTranslation()

  const navItems = [
    { href: '/portal', label: t('nav.portal') },
    { href: '/workspace', label: t('nav.workspace') },
    { href: '/automation', label: t('nav.automation') },
    { href: '/operations', label: t('nav.operations') },
    { href: '/asset-terminal', label: t('nav.assetTerminal') },
    { href: '/factorlab', label: t('nav.factorlab') },
    { href: '/macrolab', label: t('nav.macrolab') },
    { href: '/portfoliolab', label: t('nav.portfoliolab') },
    { href: '/backtestlab', label: t('nav.backtestlab') },
    { href: '/copilot', label: t('nav.copilot') },
    { href: '/runs', label: t('nav.runs') },
    { href: '/reports', label: t('nav.reports') },
    { href: '/data-sources', label: t('nav.dataSources') },
    { href: '/settings', label: t('nav.settings') },
  ]

  return (
    <nav className="bg-white shadow-sm">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          <Link href="/" className="text-xl font-bold text-primary-600">
            FinResearchOS
          </Link>

          <div className="flex space-x-8">
            {navItems.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={clsx(
                  'inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium',
                  pathname === item.href
                    ? 'border-primary-500 text-gray-900'
                    : 'border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700'
                )}
              >
                {item.label}
              </Link>
            ))}
          </div>
        </div>
      </div>
    </nav>
  )
}
