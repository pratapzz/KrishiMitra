import type { SupportedLang } from '../i18n'

export type NavTab = 'mandi' | 'home' | 'farm' | 'crops' | 'ask' | 'more'
export type CropsSubTab = 'journey' | 'advisor' | 'leaf' | 'library'
export type MoreSection = 'budget' | 'weather' | 'insights' | 'about'

export interface FarmProfile {
  id: number
  farmer_name: string
  village: string
  district: string
  state: string
  preferred_language: SupportedLang
  land_area: number
  land_unit: 'bigha' | 'katha' | 'acre'
  soil_type: string
  irrigation_availability: string
  budget_inr: number
  previous_crop: string
  current_season: string
  created_at: string
  updated_at: string
}

export interface TimelineEvent {
  id: number
  journey_id: number
  event_date: string
  event_type: string
  title: string
  details: string
  language: string
  created_at: string
}

export interface CropJourney {
  id: number
  farm_id: number
  crop_name: string
  sowing_date: string
  land_area: number
  land_unit: string
  seed_info: string
  harvest_date: string
  status: 'Planned' | 'Active' | 'Harvested'
  notes: string
  created_at: string
  updated_at: string
  timeline: TimelineEvent[]
}

export interface BudgetSummary {
  budget_inr: number
  total_spent_inr: number
  remaining_inr: number
  is_over_budget: boolean
  expense_count: number
  by_category: Record<string, number>
  estimate_notice: string
}

export interface FarmExpense {
  id: number
  farm_id: number
  journey_id: number | null
  expense_date: string
  category: string
  amount_inr: number
  description: string
  created_at: string
}

export interface HomeSummary {
  profile: FarmProfile | null
  journeys_count: number
  active_journeys: CropJourney[]
  latest_journey: CropJourney | null
  budget_summary: BudgetSummary | null
  reminder_keys: string[]
  weather_configured: boolean
  dataset_medians: Record<string, number>
  model_info: {
    selected_model: string
    model_version: string
    test_accuracy: number
    dataset_rows: number
    crop_classes: number
  }
}

export interface TopPrediction {
  crop: string
  probability: number | null
}

export interface PersonalizedAdviceResponse {
  nearest_crops?: string[]
  nearest_matches: {crop: string, similarity: number}[]
  check_readings?: boolean
  outside_fields?: string[]
  district_years?: number
  ml_result: {
    predicted_crop: string
    top_predictions: TopPrediction[]
    supports_probabilities: boolean
    warnings: string[]
    cleaned_features: Record<string, number>
    model_version: string
    selected_model: string
    training_date: string
    generated_at: string
    test_metrics: {
      accuracy: number
      macro_precision: number
      macro_recall: number
      macro_f1: number
    }
  }
  top_crop_info: CropLibraryItem
  farm_profile_used: boolean
  ml_model_scope_note: string
  why_suggested: string[]
  supporting_conditions: string[]
  unsuitable_or_risks: string[]
  missing_information: string[]
  verify_before_sowing: string[]
}

export interface CropLibraryItem {
  label: string
  display_name: string
  scientific_name: string
  category: string
  description: string
  reference_name: string
  reference_url: string
  sample_count?: number
  dataset_medians?: Record<string, number>
}

export interface ModelInsightsResponse {
  selected_model: string
  model_version: string
  training_date: string
  train_row_count: number
  test_row_count: number
  cv_comparison: Array<{
    model: string
    cv_accuracy_mean: number
    cv_accuracy_std: number
    cv_macro_f1_mean: number
    cv_macro_f1_std: number
  }>
  test_metrics: {
    accuracy: number
    macro_precision: number
    macro_recall: number
    macro_f1: number
  }
  feature_importances: Record<string, number>
  dataset_summary: {
    row_count: number
    class_count: number
    duplicate_rows: number
    missing_values: Record<string, number>
  }
}

export interface QuickQuestion {
  id: string
  question: string
}

export interface AssistantResponse {
  mode?: string
  ai_provider_configured: boolean
  fallback_mode: boolean
  is_high_risk: boolean
  matched_topic: string
  answer: string
  recommend_kvk: boolean
}

export interface VoiceRouteResponse {
  intent: string
  target_tab: NavTab | null
  target_section: string | null
  crop_label: string | null
  requires_confirmation: boolean
  blocked_destructive: boolean
  spoken_reply_key: string
}

export interface ManualWeatherProfile {
  temperature: number
  humidity: number
  rainfall: number
}

export type WeatherConditionCategory =
  | 'sunny'
  | 'cloudy'
  | 'windy'
  | 'rainy'
  | 'thunderstorm'
  | 'foggy'

export interface FieldDay {
  date: string
  high: number | null
  low: number | null
  rain: number | null
  chance: number | null
  category: WeatherConditionCategory | 'unknown'
  condition: string
}

export interface LiveWeatherData {
  forecast?: FieldDay[]
  provider: 'google_weather' | 'open_meteo'
  provider_label: string
  google_weather_configured: boolean
  is_fallback: boolean
  location_name: string
  latitude: number
  longitude: number
  temperature: number
  feels_like: number
  humidity: number
  pressure_hpa: number
  rainfall: number
  rain_probability: number
  cloud_cover: number
  uv_index: number
  dew_point: number | null
  visibility_km: number | null
  wind_speed_kmh: number
  wind_gust_kmh: number
  wind_direction_deg: number
  wind_direction_cardinal: string
  sunrise: string | null
  sunset: string | null
  is_daytime: boolean
  condition_category: WeatherConditionCategory
  condition_text: string
  icon_url: string | null
  observed_at: string
  timezone: string
  note: string
}

export interface WeatherLocationOption {
  name: string
  admin1: string
  country: string
  display_name: string
  latitude: number
  longitude: number
}

export interface LeafCheckResponse {
  assessment?: 'match'|'uncertain'|'tentative'|'unsupported'|'conflict'|'lighting'|'unavailable'
  reviewed?: boolean
  lang: string
  automated_cv_available: boolean
  crop_label: string
  has_image: boolean
  symptoms_recorded: string
  summary: string
  safety_notice: string
  next_steps: string[]
  recommend_kvk: boolean
}
