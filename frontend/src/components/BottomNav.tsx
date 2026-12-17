import React from 'react'
import { useTranslation } from 'react-i18next'
import type { NavTab } from '../types/krishimitra'

type Destination = NavTab | 'leaf'
interface BottomNavProps {
  activeTab: Destination
  onSelect: (tab: Destination) => void
}

const NAV_ITEMS: Array<{ id: Destination; labelKey: string; symbol: string }> = [
  { id: 'home', labelKey: 'nav.home', symbol: 'home' },
  { id: 'crops', labelKey: 'nav.crops', symbol: 'eco' },
  { id: 'ask', labelKey: 'nav.ask', symbol: 'mic' },
  { id: 'leaf', labelKey: 'crops.tabs.leaf', symbol: 'photo_camera' },
  { id: 'mandi', labelKey: 'mandi.nav', symbol: 'storefront' },
]

export const BottomNav: React.FC<BottomNavProps> = ({ activeTab, onSelect }) => {
  const { t } = useTranslation()

  return (
    <nav
      aria-label={t('nav.home')}
      className="fixed bottom-0 inset-x-0 z-40 bg-surface-card border-t border-outline-soft shadow-sm"
    >
      <div className="max-w-4xl mx-auto px-gutter-sm py-1.5 grid grid-cols-5 gap-1">
        {NAV_ITEMS.map(({ id, labelKey, symbol }) => {
          const isActive = activeTab === id
          return (
            <button
              key={id}
              type="button"
              onClick={() => onSelect(id)}
              aria-current={isActive ? 'page' : undefined}
              className={`flex flex-col items-center justify-center min-h-14 rounded-lg px-1 py-1 transition-colors duration-150 ${
                isActive
                  ? 'bg-primary text-on-primary'
                  : 'text-on-surface-muted hover:bg-mint-container'
              }`}
            >
              <span
                className={`material-symbols-outlined text-headline-md ${isActive ? 'ms-fill' : ''}`}
                aria-hidden="true"
              >
                {symbol}
              </span>
              <span className="font-label text-label-sm mt-0.5 text-center leading-tight">
                {t(labelKey)}
              </span>
            </button>
          )
        })}
      </div>
    </nav>
  )
}
