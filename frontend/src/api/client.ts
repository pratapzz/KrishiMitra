import {serviceFetch} from './transport'
import type {
  AssistantResponse,
  BudgetSummary,
  CropJourney,
  CropLibraryItem,
  FarmExpense,
  FarmProfile,
  HomeSummary,
  LeafCheckResponse,
  LiveWeatherData,
  ModelInsightsResponse,
  PersonalizedAdviceResponse,
  QuickQuestion,
  VoiceRouteResponse,
  WeatherLocationOption,
} from '../types/krishimitra'

export async function requestJson<T>(url: string, options?: RequestInit): Promise<T> {
  // Keep manual entry usable when an external weather provider stalls.
  const res = await serviceFetch(url, {
    signal: url.startsWith('/api/weather/') ? AbortSignal.timeout(url.startsWith('/api/weather/live') ? 25000 : 12000) : undefined,
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options?.headers || {}),
      'X-Demo-Profile': document.querySelector('meta[name="demo"]') ? '' : sessionStorage.getItem('km-profile') || '' },
  })
  if (res.status===401 && sessionStorage.getItem('km-profile')) {
    for(const key of ['km-profile','km-ending','km-ready']) sessionStorage.removeItem(key)
    window.location.replace('/?login=1')
  }
  if (!res.ok) {
    let message = `Request failed (${res.status})`
    try {
      const errBody = await res.json()
      if (errBody?.detail) {
        message = typeof errBody.detail === 'string' ? errBody.detail : JSON.stringify(errBody.detail)
      }
    } catch {
      // Ignore parse errors
    }
    throw new Error(message)
  }
  return res.json() as Promise<T>
}

export const api = {
  getHomeSummary: (lang: string = 'en') =>
    requestJson<HomeSummary>(`/api/home-summary?lang=${encodeURIComponent(lang)}`),

  getLiveWeather: (lat: number, lon: number, lang: string = 'en') =>
    requestJson<LiveWeatherData>(
      `/api/weather/live?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}&lang=${encodeURIComponent(lang)}`,
    ),

  searchWeatherLocations: (query: string, lang: string = 'en') =>
    requestJson<{ locations: WeatherLocationOption[] }>(
      `/api/weather/search-location?q=${encodeURIComponent(query)}&lang=${encodeURIComponent(lang)}`,
    ),

  getFarm: () => requestJson<{ profile: FarmProfile | null }>('/api/farm'),

  saveFarm: (payload: Omit<FarmProfile, 'id' | 'created_at' | 'updated_at'>) =>
    requestJson<{ profile: FarmProfile }>('/api/farm', {
      method: 'PUT',
      body: JSON.stringify(payload),
    }),

  getAdvisorExample: (cursor: number) =>
    requestJson<{
      row_index: number
      dataset_label: string
      inputs: Record<string, number>
      train_feature_ranges: Record<string, { min: number; max: number; median: number }>
    }>(`/api/advisor/example?cursor=${cursor}`),

  predictCrop: (payload: Record<string, number | string>) =>
    requestJson<PersonalizedAdviceResponse>('/api/advisor/predict', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  downloadReport: async (
    format: 'pdf' | 'csv',
    payload: {
      entered_params: Record<string, number>
      top_predictions: Array<{ crop: string; probability: number | null }>
      warnings: string[]
      generated_at?: string
      lang: string
    },
  ): Promise<void> => {
    const res = await serviceFetch(`/api/reports/${format}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'X-Demo-Profile':sessionStorage.getItem('km-profile')||'' },
      body: JSON.stringify(payload),
    })
    if (!res.ok) {
      throw new Error(`Report download failed (${res.status})`)
    }
    const blob = await res.blob()
    const url = URL.createObjectURL(blob)
    const anchor = document.createElement('a')
    anchor.href = url
    anchor.download = `krishimitra_report.${format}`
    document.body.appendChild(anchor)
    anchor.click()
    anchor.remove()
    URL.revokeObjectURL(url)
  },

  listJourneys: () =>
    requestJson<{ profile_exists: boolean; journeys: CropJourney[] }>('/api/journeys'),

  createJourney: (payload: {
    crop_name: string
    sowing_date: string
    land_area: number
    land_unit: string
    seed_info: string
    notes: string
    language: string
  }) =>
    requestJson<{ journey: CropJourney }>('/api/journeys', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  updateJourney: (id: number, payload: { status: string; harvest_date: string; notes: string }) =>
    requestJson<{ journey: CropJourney }>(`/api/journeys/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(payload),
    }),

  deleteJourney: (id: number) =>
    requestJson<{ status: string }>(`/api/journeys/${id}`, { method: 'DELETE' }),

  addTimelineEvent: (
    journeyId: number,
    payload: {
      event_date: string
      event_type: string
      title: string
      details: string
      language: string
    },
  ) =>
    requestJson<{ timeline: CropJourney['timeline'] }>(`/api/journeys/${journeyId}/timeline`, {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  getBudget: (lang: string = 'en') =>
    requestJson<{
      profile_exists: boolean
      summary: BudgetSummary | null
      expenses: FarmExpense[]
    }>(`/api/budget?lang=${encodeURIComponent(lang)}`),

  addExpense: (payload: {
    expense_date: string
    category: string
    amount_inr: number
    description: string
    journey_id: number | null
  }) =>
    requestJson<{ expense: FarmExpense; summary: BudgetSummary }>('/api/budget/expenses', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  deleteExpense: (id: number) =>
    requestJson<{ status: string; summary: BudgetSummary }>(`/api/budget/expenses/${id}`, {
      method: 'DELETE',
    }),

  getCrops: (lang: string = 'en') =>
    requestJson<{ crops: CropLibraryItem[] }>(`/api/crops?lang=${encodeURIComponent(lang)}`),

  getInsights: () => requestJson<ModelInsightsResponse>('/api/insights'),

  getQuickQuestions: (lang: string) =>
    requestJson<{ ai_provider_configured: boolean; questions: QuickQuestion[] }>(
      `/api/assistant/quick-questions?lang=${lang}`,
    ),

  askAssistant: (question: string, lang: string) =>
    requestJson<AssistantResponse>('/api/assistant/ask', {
      method: 'POST',
      body: JSON.stringify({ question, lang }),
    }),

  checkLeafObservation: (payload: {
    crop_name: string
    symptoms: string
    image?: string
    has_image: boolean
    lang: string
  }) =>
    requestJson<LeafCheckResponse>('/api/diagnosis/check', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),

  routeVoice: (transcript: string, lang: string) =>
    requestJson<VoiceRouteResponse>('/api/voice/route', {
      method: 'POST',
      body: JSON.stringify({ transcript, lang }),
    }),
}
