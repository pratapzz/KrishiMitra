import React, { useState } from 'react'
import { useTranslation } from 'react-i18next'
import type { SupportedLang } from '../i18n'

export type OnboardingStep = 'language' | 'farm'

interface OnboardingFlowProps {
  onPreviewLanguage: (lang: SupportedLang) => void
  onConfirmLanguage: (lang: SupportedLang) => void
}

const LANGUAGE_CARDS: ReadonlyArray<{
  code: SupportedLang
  nativeLabel: string
  subLabel: string
}> = [
  { code: 'en', nativeLabel: 'English', subLabel: 'English' },
  { code: 'hi', nativeLabel: 'हिन्दी', subLabel: 'Hindi' },
  { code: 'bn', nativeLabel: 'বাংলা', subLabel: 'Bengali' },
]

export const OnboardingFlow: React.FC<OnboardingFlowProps> = ({
  onPreviewLanguage,
  onConfirmLanguage,
}) => {
  const { t } = useTranslation()
  const [selectedLang, setSelectedLang] = useState<SupportedLang | null>(null)

  const handleSelectCard = (code: SupportedLang) => {
    setSelectedLang(code)
    onPreviewLanguage(code)
  }

  const handleLanguageContinue = () => {
    if (!selectedLang) return
    onConfirmLanguage(selectedLang)
  }

  return (
    <main className="welcome-stage">
      <div className="welcome-shell">
        <header className="welcome-land">
          <img src="/meadow/farm.svg" alt="" fetchPriority="high" />
          <div className="welcome-brand">
            <span aria-hidden="true" className="material-symbols-outlined">eco</span>
            <h1>{t('app.name')}</h1>
          </div>
          <p>{t('planner.tag')}</p>
        </header>
        <div className="welcome-panel">
          <div className="welcome-progress">
            <span>{t('planner.step', {number: 1})}</span>
            <div><i /></div>
          </div>
        {/* Step 1: Language Selection */}

          <section
            className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md"
            aria-labelledby="onboarding-lang-title"
          >
            <div className="text-center flex flex-col gap-1">
              <span className="inline-flex items-center justify-center w-11 h-11 rounded-full bg-mint-container text-primary mx-auto mb-1">
                <span className="material-symbols-outlined" aria-hidden="true">
                  translate
                </span>
              </span>
              <h2 id="onboarding-lang-title" className="font-headline text-headline-lg text-on-surface">
                {t('onboarding.languageTitle')}
              </h2>
              <p className="font-body text-body-md text-on-surface-muted">
                {t('onboarding.languageSubtitle')}
              </p>
            </div>

            <div className="flex flex-col gap-gutter-sm" role="radiogroup" aria-labelledby="onboarding-lang-title">
              {LANGUAGE_CARDS.map((card) => {
                const isActive = selectedLang === card.code
                return (
                  <button
                    key={card.code}
                    type="button"
                    role="radio"
                    aria-checked={isActive}
                    onClick={() => handleSelectCard(card.code)}
                    className={`w-full min-h-16 px-gutter-md py-gutter-sm rounded-xl border text-left flex items-center justify-between gap-gutter-sm transition-all duration-150 ${
                      isActive
                        ? 'bg-mint-container border-primary ring-2 ring-primary/25 text-on-mint-container shadow-sm'
                        : 'bg-surface-input border-outline-soft text-on-surface hover:border-primary/50 hover:bg-mint-container/40'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <b className="language-letter" aria-hidden="true">{{ en: 'A', hi: 'अ', bn: 'অ' }[card.code]}</b>
                      <span className="font-headline text-headline-md">{card.nativeLabel}</span>
                      <span className="font-body text-body-md text-on-surface-muted">
                        {card.code !== 'en' && card.subLabel}
                      </span>
                    </div>
                    <span
                      className={`material-symbols-outlined ${
                        isActive ? 'text-primary ms-fill' : 'text-outline'
                      }`}
                      aria-hidden="true"
                    >
                      {isActive ? 'check_circle' : 'radio_button_unchecked'}
                    </span>
                  </button>
                )
              })}
            </div>

            {!selectedLang && (
              <p className="font-body text-body-md text-on-surface-muted text-center">
                {t('onboarding.selectPrompt')}
              </p>
            )}

            <button
              type="button"
              disabled={!selectedLang}
              onClick={handleLanguageContinue}
              className="w-full min-h-14 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep disabled:opacity-45 disabled:cursor-not-allowed transition-colors duration-150 inline-flex items-center justify-center gap-2"
            >
              <span>{t('onboarding.continueBtn')}</span>
              <span className="material-symbols-outlined text-label-lg" aria-hidden="true">
                arrow_forward
              </span>
            </button>
          </section>
        </div>
      </div>
    </main>
  )
}
