import { FieldWeek } from './FieldWeek'
import React, { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../api/client'
import type { SupportedLang } from '../i18n'
import type { LiveWeatherData, WeatherLocationOption } from '../types/krishimitra'


interface WeatherDashboardProps {
  currentLang: SupportedLang
  liveWeather: LiveWeatherData | null
  weatherLoading: 'locating' | 'fetching' | null
  weatherError: string | null
  lastUpdatedAt: string | null
  onUseGps: () => void
  onRefreshWeather: () => void
  onSelectManualLocation: (loc: WeatherLocationOption) => void
  onManualEntry: () => void
  onOpenAdvisorWithWeather: () => void
}

function formatLocalTime(iso: string | null | undefined, lang: SupportedLang): string {
  if (!iso) return '—'
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) {
    const match = iso.match(/T(\d{2}:\d{2})/)
    return match ? match[1] : iso
  }
  const locale = lang === 'bn' ? 'bn-IN' : lang === 'hi' ? 'hi-IN' : 'en-IN'
  return new Intl.DateTimeFormat(locale, {
    hour: '2-digit',
    minute: '2-digit',
  }).format(d)
}

function getUvLevelKey(uv: number): 'low' | 'moderate' | 'high' | 'veryHigh' {
  if (uv < 3) return 'low'
  if (uv < 6) return 'moderate'
  if (uv < 8) return 'high'
  return 'veryHigh'
}

export const WeatherDashboard: React.FC<WeatherDashboardProps> = ({
  currentLang,
  liveWeather,
  weatherLoading,
  weatherError,
  lastUpdatedAt,
  onUseGps,
  onRefreshWeather,
  onSelectManualLocation,
  onManualEntry,
  onOpenAdvisorWithWeather,
}) => {
  const { t } = useTranslation()
  const [expanded, setExpanded] = useState(false)
  const [showLocationSearch, setShowLocationSearch] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const [searching, setSearching] = useState(false)
  const [searchResults, setSearchResults] = useState<WeatherLocationOption[]>([])
  const [searchError, setSearchError] = useState<string | null>(null)

  const searchTown = async (q: string) => {
    if (q.length < 2) {
      setSearchError(t('weatherDashboard.searchTooShort'))
      return
    }
    setSearchResults([])
    setSearching(true)
    setSearchError(null)
    try {
      const res = await api.searchWeatherLocations(q, currentLang)
      setSearchResults([...res.locations].sort((a,b)=>Number(b.country==='India')-Number(a.country==='India')))
      if (res.locations.length === 0) {
        setSearchError(t('weatherDashboard.noLocationsFound'))
      }
    } catch {
      setSearchError(t('home.weatherFallback'))
    } finally {
      setSearching(false)
    }
  }

  const handlePickLocation = (loc: WeatherLocationOption) => {
    onSelectManualLocation(loc)
    setShowLocationSearch(false)
    setSearchResults([])
    setSearchQuery('')
  }

  const getFarmAdvisoryText = (w: LiveWeatherData): string => {
    if (w.condition_category === 'thunderstorm' || w.rain_probability >= 65 || w.rainfall >= 5) {
      return t('weatherDashboard.advisoryRain')
    }
    if (w.wind_speed_kmh >= 18 || w.wind_gust_kmh >= 28) {
      return t('weatherDashboard.advisoryWind')
    }
    if (w.humidity >= 82) {
      return t('weatherDashboard.advisoryHumidity')
    }
    if (w.uv_index >= 7 || w.temperature >= 36) {
      return t('weatherDashboard.advisoryHeatUv')
    }
    return t('weatherDashboard.advisoryGood')
  }

  const loadingMessage = weatherLoading && t(weatherLoading === 'locating' ? 'weatherDashboard.detectingLocation' : 'weatherDashboard.fetchingWeather')
  const serviceError = weatherError === t('home.weatherFallback')
  const showSearchPanel = showLocationSearch

  const w = liveWeather
  const alert = w && (w.rain_probability>=65 || w.rainfall>=5 || w.condition_category==='thunderstorm' ||
    w.wind_speed_kmh>=18 || w.wind_gust_kmh>=28 || w.temperature>=36 || w.uv_index>=7)
  const [today] = useState(()=>new Date())
  const date = today.toLocaleDateString(currentLang+'-IN',{weekday:'short',day:'numeric',month:'short'})
  const icon = (name:string)=><span className="material-symbols-outlined" aria-hidden="true">{name}</span>
  const metrics = w ? [
    ['thermostat',w.feels_like+'°C','meadow.feels'],
    ['air',w.wind_speed_kmh+' km/h','weatherDashboard.wind'],
    ['rainy',w.rainfall+' mm','weatherDashboard.rainfall'],
    ['humidity_percentage',w.humidity+'%','weatherDashboard.humidity'],
    ['wb_twilight',formatLocalTime(w.sunrise,currentLang),'weatherDashboard.sunrise'],
    ['sunny_snowing',formatLocalTime(w.sunset,currentLang),'weatherDashboard.sunset'],
  ] : []
  return <section aria-label={t('weatherDashboard.sectionAria')} className="meadow-weather">
    <div className="meadow-heading">
      <h2>{t('home.weatherCardTitle')}</h2>
      <div>
        <button aria-label={t('weatherDashboard.changeLocationBtn')} title={t('weatherDashboard.changeLocationBtn')}
          onClick={()=>setShowLocationSearch(!showLocationSearch)} aria-expanded={showLocationSearch}>{icon('edit_location_alt')}</button>
        <button aria-label={t('weatherDashboard.refreshAria')} disabled={!!weatherLoading} onClick={onRefreshWeather}>{icon('refresh')}</button>
      </div>
    </div>
    <div className="sky-card glass">
      <div className="today-line"><strong>{t('meadow.today')}</strong><span>{date}</span></div>
      {w ? <>
        <button className="sky-place" onClick={()=>setShowLocationSearch(!showLocationSearch)}>{icon('location_on')}{w.location_name}{icon('expand_more')}</button>
        <button className="sky-reading" aria-controls="weather-details" aria-expanded={expanded}
          aria-label={t(expanded?'weatherDashboard.less':'weatherDashboard.more')} onClick={()=>setExpanded(!expanded)}>
          <div><b>{Math.round(w.temperature)}<sup>°C</sup></b><small>{w.condition_text}</small></div>
          <span className={'sky-art '+w.condition_category+(w.is_daytime?'':' night')} aria-hidden="true">
            {icon(w.is_daytime?'sunny':'dark_mode')}
            {w.condition_category!=='sunny' && icon(w.condition_category==='rainy'?'rainy':w.condition_category==='thunderstorm'?'thunderstorm':'cloud')}
          </span>
        </button>
        <button className="sky-tip" onClick={()=>setExpanded(!expanded)} aria-expanded={expanded}>
          {getFarmAdvisoryText(w)}{icon(expanded?'expand_less':'expand_more')}
        </button>
      </> : <div className="empty-sky">
        <p role="status">{loadingMessage || weatherError || t('account.location')}</p>
        <button onClick={()=>setShowLocationSearch(!showLocationSearch)}>{icon('location_on')}{t('weatherDashboard.changeLocationBtn')}</button>
        <button disabled={!!weatherLoading} onClick={serviceError?onRefreshWeather:onUseGps}>
          {icon('my_location')}{t(serviceError?'weatherDashboard.refreshBtn':'account.gps')}</button>
      </div>}
    </div>
    {w && <div className="weather-meta">
      <span>{w.provider==='google_weather'?'Google':'Open-Meteo'} · {formatLocalTime(lastUpdatedAt,currentLang)}</span>
      <button disabled={!!weatherLoading} onClick={onUseGps}>{icon('my_location')}{t('account.gps')}</button>
    </div>}
    {w && weatherLoading && <p role="status">{loadingMessage}</p>}
    {w && weatherError && <p role="alert">{weatherError}</p>}
    {showSearchPanel && <button className="manual-link" onClick={onManualEntry}>{t('home.weatherManualLabel')}</button>}
        {/* Manual Location Search Panel */}
        {showSearchPanel && (
          <div className="place-search bg-slate-800 backdrop-blur-md border border-white/25 rounded-xl p-gutter-md flex flex-col gap-gutter-sm">
            <p className="font-label text-label-md text-white">
              {t('weatherDashboard.manualLocationTitle')}
            </p>

            <div className="flex gap-2 flex-wrap">
              <button type="button" className="rounded-full bg-white/15 text-sm px-3 py-2"
                onClick={()=>handlePickLocation({name:'Bagdah',admin1:'West Bengal',country:'India',
                  display_name:'Bagdah, North 24 Parganas',latitude:23.21468,longitude:88.88628})}>
                Bagdah · North 24 Parganas
              </button>
              {['Kolkata','Barasat','Bardhaman','Siliguri'].map(city =>
                <button key={city} type="button" disabled={searching} className="rounded-full bg-white/15 text-sm px-3 py-2"
                  onClick={() => {setSearchQuery(city);void searchTown(city)}}>{city}</button>)}
            </div>
            <form onSubmit={event => {event.preventDefault(); void searchTown(searchQuery.trim())}} className="flex flex-col sm:flex-row gap-2">
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t('weatherDashboard.searchPlaceholder')}
                className="min-w-0 flex-1 min-h-11 px-3 py-2 rounded-lg bg-white text-on-surface placeholder:text-on-surface-muted border border-white/40 focus:outline-none focus:ring-2 focus:ring-amber-200 font-body text-body-md"
              />
              <button
                type="submit"
                disabled={searching}
                className="min-h-11 px-4 py-2 rounded-lg bg-amber-300 text-slate-950 font-label text-label-md hover:bg-amber-200 disabled:opacity-60 transition-colors inline-flex items-center justify-center gap-1.5"
              >
                <span className="material-symbols-outlined text-label-lg" aria-hidden="true">
                  search
                </span>
                <span>
                  {searching ? t('weatherDashboard.searching') : t('weatherDashboard.searchBtn')}
                </span>
              </button>
            </form>
            {searchError && (
              <p className="font-body text-body-md text-amber-200">{searchError}</p>
            )}
            {searchResults.length > 0 && (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-1">
                {searchResults.map((loc, idx) => (
                  <button
                    key={`${loc.latitude}-${loc.longitude}-${idx}`}
                    type="button"
                    onClick={() => handlePickLocation(loc)}
                    className="text-left px-3 py-2 rounded-lg bg-white/15 hover:bg-white/25 border border-white/20 transition-colors flex items-center justify-between gap-2"
                  >
                    <span className="font-body text-body-md text-white truncate">
                      {loc.display_name}
                    </span>
                    <span className="material-symbols-outlined text-label-md shrink-0" aria-hidden="true">
                      arrow_forward
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>
        )}

    {w && expanded && <div id="weather-details" className="meadow-details">
      <div className="meadow-heading"><h2>{t('meadow.info')}</h2>
        <button aria-label={t('weatherDashboard.less')} onClick={()=>setExpanded(false)}>{icon('expand_less')}</button></div>
      <div className="metrics glass">{metrics.map(([symbol,value,key])=><div key={key}>
        {icon(symbol)}<strong>{value}</strong><span>{t(key)}</span>
      </div>)}</div>
      <aside className={'field-note glass'+(alert?' caution':'')}>
        <strong>{t(alert?'meadow.warning':'weatherDashboard.fieldTipLabel')}{icon(alert?'warning':'eco')}</strong>
        <p>{getFarmAdvisoryText(w)}</p>
      </aside>
      {!!w.forecast?.length && <FieldWeek key={w.forecast[0].date} days={w.forecast} lang={currentLang}/>}
      <details className="glass extra-sky"><summary>{t('weatherDashboard.more')}</summary>
        <p>{t('weatherDashboard.rainProb')} · {w.rain_probability}%</p>
        <p>{t('weatherDashboard.pressure')} · {w.pressure_hpa} hPa</p>
        <p>{t('weatherDashboard.cloudCover')} · {w.cloud_cover}%</p>
        <p>{t('weatherDashboard.uvIndex')} · {w.uv_index} ({t('weatherDashboard.uvLevels.'+getUvLevelKey(w.uv_index))})</p>
        <p>{t('weatherDashboard.windGusts')} · {w.wind_gust_kmh} km/h · {w.visibility_km??'—'} km</p>
        <p>{t('weatherDashboard.dewPointInline',{temp:w.dew_point??'—'})}</p>
      </details>
      <button className="sun-button" onClick={onOpenAdvisorWithWeather}>{t('weatherDashboard.useInAdvisorBtn')} →</button>
    </div>}
  </section>
}
