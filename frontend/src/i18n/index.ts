import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'

import bn from './bn.json'
import en from './en.json'
import hi from './hi.json'

export type SupportedLang = 'bn' | 'en' | 'hi'

const STORAGE_KEY = 'krishimitra_lang'
const LANG_SELECTED_KEY = 'krishimitra_lang_selected'
const USER_NAME_KEY = 'krishimitra_user_name'
const ONBOARDING_DONE_KEY = 'krishimitra_onboarding_done'

function getInitialLanguage(): SupportedLang {
  try {
    const saved = window.localStorage.getItem(STORAGE_KEY)
    if (saved === 'bn' || saved === 'en' || saved === 'hi') {
      return saved
    }
  } catch {
    // Ignore storage errors in restricted environments
  }
  return 'en'
}

export function isLanguageSelected(): boolean {
  try {
    const selected = window.localStorage.getItem(LANG_SELECTED_KEY)
    const saved = window.localStorage.getItem(STORAGE_KEY)
    return selected === 'true' && (saved === 'bn' || saved === 'en' || saved === 'hi')
  } catch {
    return false
  }
}

export function persistLanguage(lang: SupportedLang, markSelected: boolean = true): void {
  try {
    window.localStorage.setItem(STORAGE_KEY, lang)
    if (markSelected) {
      window.localStorage.setItem(LANG_SELECTED_KEY, 'true')
    }
  } catch {
    // Ignore storage errors
  }
  document.documentElement.lang = lang
}

export function getStoredUserName(): string {
  try {
    return (window.localStorage.getItem(USER_NAME_KEY) || '').trim()
  } catch {
    return ''
  }
}

export function persistUserName(name: string): void {
  try {
    window.localStorage.setItem(USER_NAME_KEY, name.trim())
  } catch {
    // Ignore storage errors
  }
}

export function isOnboardingDone(): boolean {
  try {
    return window.localStorage.getItem(ONBOARDING_DONE_KEY) === 'true'
  } catch {
    return false
  }
}

export function markOnboardingDone(): void {
  try {
    window.localStorage.setItem(ONBOARDING_DONE_KEY, 'true')
  } catch {
    // Ignore storage errors
  }
}

i18n.use(initReactI18next).init({
  resources: {
    bn: { translation: bn },
    en: { translation: en },
    hi: { translation: hi },
  },
  lng: getInitialLanguage(),
  fallbackLng: 'en',
  interpolation: {
    escapeValue: false,
  },
})

document.documentElement.lang = i18n.language

export default i18n
