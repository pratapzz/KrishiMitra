import {FarmerPortrait} from '../components/FarmerPortrait'
import React from 'react'
import { useTranslation } from 'react-i18next'

import { WeatherDashboard } from '../components/WeatherDashboard'
import type { SupportedLang } from '../i18n'
import type {
  CropsSubTab,
  HomeSummary,
  LiveWeatherData,
  MoreSection,
  NavTab,
  WeatherLocationOption,
} from '../types/krishimitra'

interface HomePageProps {
  summary: HomeSummary
  userName: string
  currentLang: SupportedLang
  liveWeather: LiveWeatherData | null
  weatherLoading: 'locating' | 'fetching' | null
  weatherError: string | null
  lastWeatherUpdatedAt: string | null
  onUseGps: () => void
  onFetchLiveWeather: () => void
  onSelectManualLocation: (loc: WeatherLocationOption) => void
  onNavigate: (tab: NavTab, cropsSub?: CropsSubTab, moreSec?: MoreSection) => void
  onStartVoiceFromHome: () => void
}

const REMINDER_ICON_MAP: Record<string, string> = {
  setup_farm: 'landscape',
  soil_test: 'science',
  irrigation_update: 'water_drop',
  set_budget: 'account_balance_wallet',
  start_journey: 'calendar_month',
  log_observation: 'edit_note',
  over_budget: 'warning',
}

export const HomePage: React.FC<HomePageProps> = ({
  summary,
  userName,
  currentLang,
  liveWeather,
  weatherLoading,
  weatherError,
  lastWeatherUpdatedAt,
  onUseGps,
  onFetchLiveWeather,
  onSelectManualLocation,
  onNavigate,
  onStartVoiceFromHome,
}) => {
  const { t } = useTranslation()
  const profile = summary.profile
  const budget = summary.budget_summary
  const displayName = profile?.farmer_name?.trim() || userName.trim()
  const [reminders,showReminders] = React.useState(false)
  const [all,showAll] = React.useState(false)
  const [hour] = React.useState(()=>new Date().getHours())
  const cards = [
    ['farm', t('nav.farm'), ()=>onNavigate('farm')],
    ['crops', t('crops.tabs.advisor'), ()=>onNavigate('crops','advisor')],
    ['guide', t('crops.tabs.journey'), ()=>onNavigate('crops','journey')],
    ['budget', t('more.sections.budget'), ()=>profile?onNavigate('more',undefined,'budget'):onNavigate('farm')],
  ] as const
  return <div className="meadow">
    <aside className="meadow-welcome">
      <div className="meadow-top">
        <button className="circle-action bell" aria-label={t('home.remindersTitle')} aria-expanded={reminders}
          onClick={()=>showReminders(!reminders)}>
          <span className="material-symbols-outlined ms-fill" aria-hidden="true">notifications</span>
          {summary.reminder_keys.length>0 && <i/>}
        </button>
        <button className="meadow-user" onClick={()=>onNavigate('farm')}>
          <span><small>{t(hour<12?'meadow.am':hour<17?'meadow.pm':'meadow.eve')}</small>
            <strong>{displayName || t('app.name')}</strong></span>
          <img alt="" src="/krishimitra-logo.png?v=mitra"/>
        </button>
      </div>
      {reminders && <div className="meadow-reminders glass">
        <strong>{t('home.remindersTitle')}</strong>
        {summary.reminder_keys.length===0 && <p>{t('meadow.clear')}</p>}
        {summary.reminder_keys.map(key=><p key={key}><span aria-hidden="true" className="material-symbols-outlined">{REMINDER_ICON_MAP[key]||'eco'}</span>{t('home.reminders.'+key)}</p>)}
      </div>}
      <div className="farmer-poster">
        <p>{t('meadow.welcome')}</p>
        <h2>{t('app.name')}</h2>
        <FarmerPortrait/>
        <button className="sun-button" onClick={onStartVoiceFromHome}><span className="material-symbols-outlined">mic</span>{t('home.askVoiceCta')}</button>
      </div>
    </aside>
    <div className="meadow-main">
      <WeatherDashboard
        currentLang={currentLang}
        liveWeather={liveWeather}
        weatherLoading={weatherLoading}
        weatherError={weatherError}
        lastUpdatedAt={lastWeatherUpdatedAt}
        onUseGps={onUseGps}
        onRefreshWeather={onFetchLiveWeather}
        onSelectManualLocation={onSelectManualLocation}
        onManualEntry={() => onNavigate('more', undefined, 'weather')}
        onOpenAdvisorWithWeather={() => onNavigate('crops', 'advisor')}
      />

      <div className="meadow-heading">
        <h2>{t('meadow.manage')}</h2>
        <button onClick={()=>showAll(!all)} aria-expanded={all}>{t(all?'meadow.less':'meadow.all')} <span aria-hidden="true">{all?'−':'›'}</span></button>
      </div>
      <div className="meadow-cards">
        {cards.map(([art,label,go])=><button key={art} className="glass" onClick={go}>
          <img alt="" src={'/meadow/'+art+'.svg'}/><strong>{label}</strong>
        </button>)}
      </div>
      {all && <div className="meadow-summary">
      {/* Primary 2x2 Summary Cards */}
      <section className="farm-grid grid grid-cols-1 md:grid-cols-2 gap-gutter-md items-stretch">
        {/* My Farm Card */}
        <article className="bg-mint-container text-on-mint-container rounded-xl p-gutter-lg shadow-sm flex flex-col justify-between gap-gutter-md h-full">
          <div className="flex flex-col gap-gutter-sm">
            <header className="flex items-center justify-between gap-gutter-sm">
              <div className="flex items-center gap-gutter-sm">
                <div className="w-10 h-10 rounded-full bg-surface-card text-primary flex items-center justify-center shrink-0">
                  <span className="material-symbols-outlined" aria-hidden="true">
                    landscape
                  </span>
                </div>
                <h3 className="font-headline text-headline-md text-on-mint-container">
                  {t('home.farmCardTitle')}
                </h3>
              </div>
            </header>
            {profile ? (
              <div className="flex flex-col gap-1">
                <p className="font-title text-title-md text-on-mint-container font-mono-num">
                  {profile.land_area} {t(`farm.units.${profile.land_unit}`)} •{' '}
                  {t(`farm.seasons.${profile.current_season}`, {
                    defaultValue: profile.current_season,
                  })}
                </p>
                {[profile.village, profile.district, profile.state].filter(Boolean).length > 0 && (
                  <p className="font-body text-body-md text-on-surface-muted">
                    {[profile.village, profile.district, profile.state].filter(Boolean).join(', ')}
                  </p>
                )}
                <p className="font-body text-body-md text-on-surface-muted">
                  {t('farm.irrigationLabel')}:{' '}
                  {t(`farm.irrigationModes.${profile.irrigation_availability}`, {
                    defaultValue: profile.irrigation_availability,
                  })}
                </p>
              </div>
            ) : (
              <p className="font-body text-body-md text-on-surface-muted">
                {t('home.farmCardEmpty')}
              </p>
            )}
          </div>
          <footer>
            <button
              type="button"
              onClick={() => onNavigate('farm')}
              className="inline-flex items-center justify-center w-full min-h-12 rounded-full bg-surface-card text-primary font-label text-label-lg px-gutter-md py-gutter-sm shadow-sm hover:bg-surface transition-colors duration-150"
            >
              {profile ? t('home.farmCardAction') : t('home.farmCardSetup')}
            </button>
          </footer>
        </article>

        <article className="bg-surface-card rounded-xl p-gutter-lg flex flex-col gap-3">
          <h3 className="flex gap-2 items-center font-headline text-headline-md">
            <span className="material-symbols-outlined text-primary" aria-hidden="true">account_balance_wallet</span>
            {t('more.budget.title')}
          </h3>
          {budget ? (
            <>
              <div className="flex items-baseline gap-2">
                <strong className={budget.is_over_budget ? 'text-error' : 'text-primary'}>
                  ₹{budget.remaining_inr.toLocaleString('en-IN')}
                </strong>
                {t('more.budget.remaining')}
              </div>
              {budget.budget_inr > 0 && (
                <progress className="w-full h-3 accent-primary" aria-label={t('more.budget.totalSpent')}
                  value={budget.total_spent_inr} max={budget.budget_inr} />
              )}
              <p>{t('more.budget.totalSpent')} ₹{budget.total_spent_inr.toLocaleString('en-IN')} · {t('more.budget.totalBudget')} ₹{budget.budget_inr.toLocaleString('en-IN')}</p>
            </>
          ) : <p>{t('more.budget.needFarm')}</p>}
          <button type="button" className="rounded-full bg-mint-container text-primary mt-auto min-h-12 font-semibold"
            onClick={() => profile ? onNavigate('more', undefined, 'budget') : onNavigate('farm')}>
            {profile ? t('more.sections.budget') : t('home.farmCardSetup')}
          </button>
        </article>

        {/* Current Crops Card */}
        <article className="bg-yellow-container text-on-yellow-container rounded-xl p-gutter-lg shadow-sm flex flex-col justify-between gap-gutter-md h-full">
          <div className="flex flex-col gap-gutter-sm">
            <header className="flex items-center gap-gutter-sm">
              <div className="w-10 h-10 rounded-full bg-surface-card text-on-yellow-container flex items-center justify-center shrink-0">
                <span className="material-symbols-outlined" aria-hidden="true">
                  grass
                </span>
              </div>
              <h3 className="font-headline text-headline-md text-on-yellow-container">
                {t('home.cropsCardTitle')}
              </h3>
            </header>
            {summary.latest_journey ? (
              <div className="flex flex-col gap-1">
                <p className="font-title text-title-md text-on-yellow-container">
                  {summary.latest_journey.crop_name} (
                  {t(`crops.journey.statuses.${summary.latest_journey.status}`, {
                    defaultValue: summary.latest_journey.status,
                  })}
                  )
                </p>
                <p className="font-body text-body-md text-on-yellow-container">
                  {t('home.cropsCount', { count: summary.journeys_count })}
                </p>
              </div>
            ) : (
              <p className="font-body text-body-md text-on-yellow-container text-pretty">
                {t('home.cropsEmpty')}
              </p>
            )}
          </div>
          <footer>
            <button
              type="button"
              onClick={() => onNavigate('crops', 'journey')}
              className="inline-flex items-center justify-center w-full min-h-12 rounded-full bg-surface-card text-on-yellow-container font-label text-label-lg px-gutter-md py-gutter-sm shadow-sm hover:bg-surface transition-colors duration-150"
            >
              {t('home.cropsOpen')}
            </button>
          </footer>
        </article>

        {/* Important Reminders Card */}
        <article className="bg-lavender-container text-on-lavender-container rounded-xl p-gutter-lg shadow-sm flex flex-col gap-gutter-sm h-full">
          <header className="flex items-center gap-gutter-sm">
            <div className="w-10 h-10 rounded-full bg-surface-card text-on-lavender-container flex items-center justify-center shrink-0">
              <span className="material-symbols-outlined" aria-hidden="true">
                notifications_active
              </span>
            </div>
            <h3 className="font-headline text-headline-md text-on-lavender-container">
              {t('home.remindersTitle')}
            </h3>
          </header>
          <ul className="flex flex-col gap-gutter-sm">
            {summary.reminder_keys.map((rk) => (
              <li
                key={rk}
                className="bg-surface-card text-on-surface rounded-md p-gutter-sm font-body text-body-md flex items-start gap-gutter-sm"
              >
                <span
                  className="material-symbols-outlined text-primary text-title-md mt-0.5 shrink-0"
                  aria-hidden="true"
                >
                  {REMINDER_ICON_MAP[rk] || 'eco'}
                </span>
                <span>{t(`home.reminders.${rk}`)}</span>
              </li>
            ))}
          </ul>
        </article>
      </section>

      <button className="sun-button" onClick={()=>onNavigate('crops','library')}>{t('home.quickLibrary')} →</button>
      </div>}
      <div className="meadow-shortcuts">
        <button onClick={onStartVoiceFromHome}><span className="material-symbols-outlined">mic</span>{t('home.askVoiceCta')}</button>
        <button onClick={()=>onNavigate('crops','library')}><span className="material-symbols-outlined">menu_book</span>{t('home.quickLibrary')}</button>
      </div>
    </div>
  </div>
}
