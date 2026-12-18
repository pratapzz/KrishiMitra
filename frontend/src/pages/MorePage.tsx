import { MeadowTitle } from '../components/MeadowTitle'
import React, { useCallback, useEffect, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../api/client'
import type { SupportedLang } from '../i18n'
import type {
  BudgetSummary,
  FarmExpense,
  LiveWeatherData,
  ManualWeatherProfile,
  ModelInsightsResponse,
  MoreSection,
} from '../types/krishimitra'

interface MorePageProps {
  onSignIn?: () => void
  onLogout?: () => void
  section: MoreSection
  onSectionChange: (sec: MoreSection) => void
  currentLang: SupportedLang
  userName: string
  onUpdateUserName: (name: string) => Promise<void>
  onLanguageChange: (lang: SupportedLang) => void
  manualWeather: ManualWeatherProfile | null
  liveWeather: LiveWeatherData | null
  weatherLoading: boolean
  weatherError: string | null
  onFetchLiveWeather: () => void
  datasetMedians: Record<string, number>
  onApplyWeather: (weather: ManualWeatherProfile) => void
  onGoToFarm: () => void
  onBudgetChanged: () => void
}

const EXPENSE_CATEGORIES = [
  'Seeds',
  'Fertilizers',
  'Irrigation',
  'Labour',
  'Pesticides',
  'Other',
] as const

const INPUT_CLS =
  'w-full min-h-12 px-gutter-md py-gutter-sm rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-body text-body-lg'

const MONO_INPUT_CLS =
  'w-full min-h-12 px-gutter-md py-gutter-sm rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-mono-num text-mono-md'

export const MorePage: React.FC<MorePageProps> = ({
  section,
  onSectionChange,
  currentLang,
  userName,
  onUpdateUserName,
  onLanguageChange,
  manualWeather,
  liveWeather,
  weatherLoading,
  weatherError,
  onFetchLiveWeather,
  datasetMedians,
  onApplyWeather,
  onSignIn,
  onLogout,
  onGoToFarm,
  onBudgetChanged,
}) => {
  const { t } = useTranslation()
  const activeTabBtnRef = useRef<HTMLButtonElement | null>(null)

  useEffect(() => {
    activeTabBtnRef.current?.scrollIntoView({ inline: 'center', block: 'nearest' })
  }, [section])

  // Budget state
  const [profileExists, setProfileExists] = useState(true)
  const [budgetSummary, setBudgetSummary] = useState<BudgetSummary | null>(null)
  const [expenses, setExpenses] = useState<FarmExpense[]>([])
  const [expCat, setExpCat] = useState<string>('Seeds')
  const [expAmt, setExpAmt] = useState('500')
  const [expDate, setExpDate] = useState(() => new Date().toISOString().slice(0, 10))
  const [expDesc, setExpDesc] = useState('')
  const [budgetErr, setBudgetErr] = useState<string | null>(null)
  const [confirmDeleteExpId, setConfirmDeleteExpId] = useState<number | null>(null)

  // Weather state
  const [wTemp, setWTemp] = useState(
    String(manualWeather?.temperature ?? datasetMedians.temperature ?? 25.6),
  )
  const [wHum, setWHum] = useState(
    String(manualWeather?.humidity ?? datasetMedians.humidity ?? 80.47),
  )
  const [wRain, setWRain] = useState(
    String(manualWeather?.rainfall ?? datasetMedians.rainfall ?? 94.87),
  )
  const [weatherSavedMsg, setWeatherSavedMsg] = useState<string | null>(null)

  const appliedLive = liveWeather &&
    manualWeather?.temperature === liveWeather.temperature &&
    manualWeather.humidity === liveWeather.humidity &&
    manualWeather.rainfall === liveWeather.rainfall
  const [weatherSource, setWeatherSource] = useState({
    liveWeather: null as LiveWeatherData | null, manualWeather, currentLang,
  })
  if (
    liveWeather !== weatherSource.liveWeather ||
    manualWeather !== weatherSource.manualWeather ||
    currentLang !== weatherSource.currentLang
  ) {
    setWeatherSource({ liveWeather, manualWeather, currentLang })
    if (appliedLive) {
      setWTemp(String(liveWeather.temperature))
      setWHum(String(liveWeather.humidity))
      setWRain(String(liveWeather.rainfall))
      setWeatherSavedMsg(t('more.weather.appliedLiveMsg'))
    }
  }

  // Insights state
  const [insightsError, setInsightsError] = useState(false)
  const [insights, setInsights] = useState<ModelInsightsResponse | null>(null)

  // Settings display name state
  const [settingsName, setSettingsName] = useState(userName)
  const [settingsNameMsg, setSettingsNameMsg] = useState<string | null>(null)

  const [previousName, setPreviousName] = useState(userName)
  if (previousName !== userName) {
    setPreviousName(userName)
    setSettingsName(userName)
  }

  const loadBudget = useCallback(() => {
    return api.getBudget(currentLang).then((res) => {
      setProfileExists(res.profile_exists)
      setBudgetSummary(res.summary)
      setExpenses(res.expenses)
    }).catch((err) => {
      setBudgetErr(err instanceof Error ? err.message : t('app.loadError'))
    })
  }, [currentLang, t])

  useEffect(() => {
    if (section === 'budget') {
      loadBudget()
    } else if (section === 'insights' && !insights) {
      api.getInsights().then(setInsights).catch(() => setInsightsError(true))
    }
  }, [section, currentLang, loadBudget, insights])

  const handleAddExpense = async (e: React.FormEvent) => {
    e.preventDefault()
    setBudgetErr(null)
    const amt = Number(expAmt)
    if (Number.isNaN(amt) || amt <= 0) {
      setBudgetErr(t('farm.invalidNumber'))
      return
    }
    try {
      await api.addExpense({
        expense_date: expDate,
        category: expCat,
        amount_inr: amt,
        description: expDesc.trim(),
        journey_id: null,
      })
      setExpDesc('')
      await loadBudget()
      onBudgetChanged()
    } catch (err) {
      setBudgetErr(err instanceof Error ? err.message : t('app.loadError'))
    }
  }

  const handleConfirmDeleteExpense = async () => {
    if (confirmDeleteExpId === null) return
    try {
      await api.deleteExpense(confirmDeleteExpId)
    } catch (err) {
      setConfirmDeleteExpId(null)
      setBudgetErr(err instanceof Error ? err.message : t('app.loadError'))
      return
    }
    setConfirmDeleteExpId(null)
    await loadBudget()
    onBudgetChanged()
  }

  const handleWeatherSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onApplyWeather({
      temperature: Number(wTemp),
      humidity: Number(wHum),
      rainfall: Number(wRain),
    })
    setWeatherSavedMsg(t('more.weather.appliedMsg'))
  }

  return (
    <div className="flex flex-col gap-gutter-md">
      {/* Stitch More Sub-navigation Tabs */}
      <div className="meadow-tabs bg-surface-card rounded-full p-1 border border-outline-soft shadow-sm overflow-x-auto no-scrollbar">
        <div
          role="tablist"
          aria-label={t('more.title')}
          className="flex items-center gap-1 min-w-max md:grid md:min-w-0 md:grid-cols-4"
        >
          {(
            [
              ['about', 'settings', 'account.settings'],
              ['budget', 'account_balance_wallet', 'more.sections.budget'],
              ['weather', 'partly_cloudy_day', 'more.sections.weather'],
              ['insights', 'analytics', 'more.sections.insights'],

            ] as const
          ).map(([id, symbol, labelKey]) => {
            const active = section === id
            return (
              <button
                key={id}
                ref={active ? activeTabBtnRef : null}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => onSectionChange(id)}
                className={`inline-flex items-center justify-center gap-1.5 min-h-10 px-gutter-md rounded-full font-label text-label-md whitespace-nowrap transition-colors duration-150 ${
                  active
                    ? 'bg-primary text-on-primary'
                    : 'text-on-surface-muted hover:bg-mint-container'
                }`}
              >
                <span className="material-symbols-outlined text-label-lg" aria-hidden="true">
                  {symbol}
                </span>
                <span>{t(labelKey)}</span>
              </button>
            )
          })}
        </div>
      </div>

      {/* SECTION 1: FARMING BUDGET (farming_budget/code.html) */}
      {section === 'budget' && (
        <div className="flex flex-col gap-gutter-md">
          <MeadowTitle scene="budget" title={t('more.budget.title')} subtitle={t('more.budget.noFakeNotice')} />

          {!profileExists ? (
            <div className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col items-start gap-gutter-md">
              <p className="font-body text-body-lg text-on-surface">{t('more.budget.needFarm')}</p>
              <button
                type="button"
                onClick={onGoToFarm}
                className="min-h-12 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep transition-colors"
              >
                {t('crops.journey.goFarm')}
              </button>
            </div>
          ) : (
            <>
              {budgetSummary && (
                <>
                  <section className="grid grid-cols-1 sm:grid-cols-3 gap-gutter-sm">
                    <div className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                      <p className="font-label text-label-sm text-on-surface-muted">
                        {t('more.budget.totalBudget')}
                      </p>
                      <p className="font-headline text-headline-lg text-primary font-mono-num mt-1">
                        {t('app.currencyPrefix')} {budgetSummary.budget_inr.toLocaleString()}
                      </p>
                    </div>
                    <div className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                      <p className="font-label text-label-sm text-on-surface-muted">
                        {t('more.budget.totalSpent')}
                      </p>
                      <p className="font-headline text-headline-lg text-primary font-mono-num mt-1">
                        {t('app.currencyPrefix')} {budgetSummary.total_spent_inr.toLocaleString()}
                      </p>
                    </div>
                    <div className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                      <p className="font-label text-label-sm text-on-surface-muted">
                        {t('more.budget.remaining')}
                      </p>
                      <p className="font-headline text-headline-lg text-primary font-mono-num mt-1">
                        {t('app.currencyPrefix')} {budgetSummary.remaining_inr.toLocaleString()}
                      </p>
                    </div>
                  </section>

                  {budgetSummary.is_over_budget && (
                    <aside className="bg-yellow-container text-on-yellow-container rounded-lg p-gutter-md font-body text-body-md flex items-center gap-gutter-sm">
                      <span className="material-symbols-outlined shrink-0" aria-hidden="true">
                        warning
                      </span>
                      <span>{t('more.budget.overBudget')}</span>
                    </aside>
                  )}
                </>
              )}

              {/* Add Expense Form */}
              <form
                onSubmit={handleAddExpense}
                className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md"
              >
                <h3 className="font-headline text-headline-md text-on-surface">
                  {t('more.budget.addExpense')}
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
                  <label className="flex flex-col gap-1">
                    <span className="font-label text-label-md text-on-surface">
                      {t('more.budget.category')}
                    </span>
                    <select
                      value={expCat}
                      onChange={(e) => setExpCat(e.target.value)}
                      className={INPUT_CLS}
                    >
                      {EXPENSE_CATEGORIES.map((c) => (
                        <option key={c} value={c}>
                          {t(`more.budget.categories.${c}`)}
                        </option>
                      ))}
                    </select>
                  </label>
                  <label className="flex flex-col gap-1">
                    <span className="font-label text-label-md text-on-surface">
                      {t('more.budget.amount')}
                    </span>
                    <input
                      type="number"
                      min="1"
                      step="1"
                      value={expAmt}
                      onChange={(e) => setExpAmt(e.target.value)}
                      className={MONO_INPUT_CLS}
                    />
                  </label>
                  <label className="flex flex-col gap-1">
                    <span className="font-label text-label-md text-on-surface">
                      {t('more.budget.date')}
                    </span>
                    <input
                      type="date"
                      value={expDate}
                      onChange={(e) => setExpDate(e.target.value)}
                      className={MONO_INPUT_CLS}
                    />
                  </label>
                </div>

                <label className="flex flex-col gap-1">
                  <span className="font-label text-label-md text-on-surface">
                    {t('more.budget.desc')}
                  </span>
                  <input
                    type="text"
                    value={expDesc}
                    onChange={(e) => setExpDesc(e.target.value)}
                    placeholder={t('more.budget.descPlaceholder')}
                    className={INPUT_CLS}
                  />
                </label>

                {budgetErr && (
                  <p className="font-label text-label-md text-error">{budgetErr}</p>
                )}

                <button
                  type="submit"
                  className="w-full min-h-14 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep transition-colors duration-150"
                >
                  {t('more.budget.saveExpense')}
                </button>
              </form>

              {/* Expense List */}
              <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
                <h3 className="font-headline text-headline-md text-on-surface">
                  {t('more.budget.history')}
                </h3>
                {expenses.length === 0 ? (
                  <p className="font-body text-body-md text-on-surface-muted">
                    {t('more.budget.empty')}
                  </p>
                ) : (
                  <div className="flex flex-col gap-gutter-sm">
                    {expenses.map((exp) => (
                      <div
                        key={exp.id}
                        className="p-gutter-md rounded-md bg-surface flex items-center justify-between gap-gutter-sm"
                      >
                        <div>
                          <p className="font-title text-title-md text-on-surface">
                            {t(`more.budget.categories.${exp.category}`, {
                              defaultValue: exp.category,
                            })}
                            {exp.description ? ` — ${exp.description}` : ''}
                          </p>
                          <p className="font-body text-label-sm text-on-surface-muted font-mono-num">
                            {exp.expense_date}
                          </p>
                        </div>
                        <div className="flex items-center gap-gutter-sm shrink-0">
                          <span className="font-mono-num text-mono-md text-primary">
                            {t('app.currencyPrefix')} {exp.amount_inr.toLocaleString()}
                          </span>
                          <button
                            type="button"
                            aria-label={t('app.delete')}
                            onClick={() => setConfirmDeleteExpId(exp.id)}
                            className="w-10 h-10 rounded-md bg-surface-card border border-outline-soft text-error flex items-center justify-center hover:bg-error/10 transition-colors"
                          >
                            <span className="material-symbols-outlined text-title-md" aria-hidden="true">
                              delete
                            </span>
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </section>
            </>
          )}

          {confirmDeleteExpId !== null && (
            <div
              role="dialog"
              aria-modal="true"
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4"
            >
              <div className="bg-surface-card rounded-2xl max-w-sm w-full p-gutter-lg shadow-lg border border-outline-soft flex flex-col gap-gutter-md">
                <h3 className="font-headline text-headline-md text-on-surface">
                  {t('app.confirmDeleteTitle')}
                </h3>
                <p className="font-body text-body-md text-on-surface-muted">
                  {t('app.confirmDeleteBody')}
                </p>
                <div className="flex gap-gutter-sm">
                  <button
                    type="button"
                    onClick={() => setConfirmDeleteExpId(null)}
                    className="min-h-12 flex-1 rounded-full border border-outline-soft bg-surface font-label text-label-lg text-on-surface"
                  >
                    {t('app.cancel')}
                  </button>
                  <button
                    type="button"
                    onClick={handleConfirmDeleteExpense}
                    className="min-h-12 flex-1 rounded-full bg-error font-label text-label-lg text-on-error"
                  >
                    {t('app.delete')}
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* SECTION 2: LOCAL WEATHER (local_weather/code.html) */}
      {section === 'weather' && (
        <div className="flex flex-col gap-gutter-md">
          <MeadowTitle scene="cloud" title={t(liveWeather?'more.weather.liveTitle':'more.weather.title')} subtitle={t('more.weather.explanation')}/>
          <section className="bg-sky-container text-on-sky-container rounded-2xl p-gutter-lg shadow-sm flex flex-col gap-gutter-sm">
            <span className="inline-flex items-center gap-1.5 self-start px-gutter-sm py-1 rounded-full bg-surface-card text-primary font-label text-label-sm">
              <span className="material-symbols-outlined text-label-md" aria-hidden="true">
                {liveWeather ? 'my_location' : 'partly_cloudy_day'}
              </span>
              <span>
                {liveWeather
                  ? liveWeather.provider === 'google_weather'
                    ? t('more.weather.statusLiveGoogle')
                    : t('more.weather.statusLiveFallback')
                  : t('more.weather.statusOffline')}
              </span>
            </span>
            {liveWeather && (
              <div className="bg-surface-card rounded-xl p-gutter-md grid grid-cols-2 md:grid-cols-4 gap-gutter-sm border border-outline-soft">
                <div>
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.weather.locationLabel')}
                  </p>
                  <p className="font-title text-title-sm text-on-surface mt-0.5">
                    {liveWeather.location_name}
                  </p>
                  <p className="font-mono-num text-label-sm text-on-surface-muted">
                    {liveWeather.latitude}, {liveWeather.longitude}
                  </p>
                </div>
                <div>
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.weather.conditionLabel')}
                  </p>
                  <div className="flex items-center gap-1.5 mt-0.5">
                    {liveWeather.icon_url && (
                      <img
                        src={liveWeather.icon_url}
                        alt={liveWeather.condition_text}
                        className="w-6 h-6 object-contain"
                      />
                    )}
                    <p className="font-title text-title-sm text-on-surface">
                      {liveWeather.condition_text}
                    </p>
                  </div>
                </div>
                <div>
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.weather.temp')}
                  </p>
                  <p className="font-title text-title-sm text-primary font-mono-num mt-0.5">
                    {liveWeather.temperature}°C ({liveWeather.humidity}%)
                  </p>
                </div>
                <div>
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.weather.windLabel')}
                  </p>
                  <p className="font-title text-title-sm text-on-surface font-mono-num mt-0.5">
                    {liveWeather.wind_speed_kmh} km/h
                  </p>
                </div>
              </div>
            )}

            {!liveWeather?.google_weather_configured && (
              <p className="font-body text-body-sm text-on-sky-container/85">
                {t('more.weather.googleKeyHint')}
              </p>
            )}

            {weatherError && (
              <p className="font-body text-body-md text-error bg-surface-card rounded-md px-gutter-sm py-2">
                {weatherError}
              </p>
            )}

            <button
              type="button"
              disabled={weatherLoading}
              onClick={onFetchLiveWeather}
              className="inline-flex items-center justify-center gap-2 self-start min-h-12 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep disabled:opacity-60 transition-colors duration-150"
            >
              <span className="material-symbols-outlined text-label-lg" aria-hidden="true">
                my_location
              </span>
              <span>
                {weatherLoading
                  ? t('more.weather.fetchingLive')
                  : t('more.weather.fetchLiveBtn')}
              </span>
            </button>
          </section>

          <form
            onSubmit={handleWeatherSubmit}
            className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md"
          >
            <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
              <label className="flex flex-col gap-1">
                <span className="font-label text-label-md text-on-surface">
                  {t('more.weather.temp')}
                </span>
                <input
                  type="number"
                  step="0.1"
                  required value={wTemp}
                  onChange={(e) => { setWeatherSavedMsg(null); setWTemp(e.target.value) }}
                  className={MONO_INPUT_CLS}
                />
              </label>
              <label className="flex flex-col gap-1">
                <span className="font-label text-label-md text-on-surface">
                  {t('more.weather.humidity')}
                </span>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  max="100"
                  required value={wHum}
                  onChange={(e) => { setWeatherSavedMsg(null); setWHum(e.target.value) }}
                  className={MONO_INPUT_CLS}
                />
              </label>
              <label className="flex flex-col gap-1">
                <span className="font-label text-label-md text-on-surface">
                  {t('more.weather.rainfall')}
                </span>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  required value={wRain}
                  onChange={(e) => { setWeatherSavedMsg(null); setWRain(e.target.value) }}
                  className={MONO_INPUT_CLS}
                />
              </label>
            </div>

            {weatherSavedMsg && (
              <div className="bg-mint-container text-on-mint-container rounded-md p-gutter-sm flex items-center gap-gutter-sm font-body text-body-md">
                <span className="material-symbols-outlined text-primary shrink-0" aria-hidden="true">
                  check_circle
                </span>
                <span>{weatherSavedMsg}</span>
              </div>
            )}

            <button
              type="submit"
              className="w-full min-h-14 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep transition-colors duration-150"
            >
              {t('more.weather.applyBtn')}
            </button>
          </form>
        </div>
      )}

      {/* SECTION 3: MODEL INSIGHTS (model_info/code.html) */}
      {section === 'insights' && (
        <div className="flex flex-col gap-gutter-md">
          <MeadowTitle scene="guide" title={t('more.insights.title')} />

          {insightsError && !insights && <p role="alert">{t('app.loadError')}</p>}
          {insights && (
            <>
              {/* 4 Real Metrics */}
              <section className="grid grid-cols-2 md:grid-cols-4 gap-gutter-sm">
                <div className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.insights.accuracy')}
                  </p>
                  <p className="font-headline text-headline-lg text-primary font-mono-num mt-1">
                    {(insights.test_metrics.accuracy * 100).toFixed(2)}%
                  </p>
                </div>
                <div className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.insights.macroF1')}
                  </p>
                  <p className="font-headline text-headline-lg text-primary font-mono-num mt-1">
                    {(insights.test_metrics.macro_f1 * 100).toFixed(2)}%
                  </p>
                </div>
                <div className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.insights.precision')}
                  </p>
                  <p className="font-headline text-headline-lg text-primary font-mono-num mt-1">
                    {(insights.test_metrics.macro_precision * 100).toFixed(2)}%
                  </p>
                </div>
                <div className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                  <p className="font-label text-label-sm text-on-surface-muted">
                    {t('more.insights.recall')}
                  </p>
                  <p className="font-headline text-headline-lg text-primary font-mono-num mt-1">
                    {(insights.test_metrics.macro_recall * 100).toFixed(2)}%
                  </p>
                </div>
              </section>

              {/* 5-Fold Cross Validation Comparison */}
              <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
                <h3 className="font-headline text-headline-md text-on-surface">
                  {t('more.insights.modelComparison')}
                </h3>
                <div className="flex flex-col gap-gutter-sm">
                  {insights.cv_comparison.map((row) => (
                    <div key={row.model}>
                      <div className="flex justify-between font-body text-body-md font-mono-num mb-1">
                        <span>{row.model}</span>
                        <span>{(row.cv_macro_f1_mean * 100).toFixed(2)}%</span>
                      </div>
                      <div className="w-full h-2.5 rounded-full bg-mint-container overflow-hidden">
                        <div
                          className="km-score h-full bg-primary rounded-full"
                          style={{ width: `${Math.max(2, row.cv_macro_f1_mean * 100)}%` }}
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </section>

              {/* Feature Importance */}
              <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
                <h3 className="font-headline text-headline-md text-on-surface">
                  {t('more.insights.featureImportance')}
                </h3>
                <div className="flex flex-col gap-gutter-xs">
                  {Object.entries(insights.feature_importances)
                    .sort((a, b) => b[1] - a[1])
                    .map(([feat, imp]) => (
                      <div key={feat} className="mt-1 first:mt-0">
                        <div className="flex justify-between font-body text-body-md font-mono-num mb-1">
                          <span>{t(`crops.advisor.features.${feat}`)}</span>
                          <span>{(imp * 100).toFixed(1)}%</span>
                        </div>
                        <div className="w-full h-2 rounded-full bg-mint-container overflow-hidden">
                          <div
                            className="km-score h-full bg-primary rounded-full"
                            style={{ width: `${Math.min(100, imp * 300)}%` }}
                          />
                        </div>
                      </div>
                    ))}
                </div>
              </section>

              {/* Dataset Summary & Limitations */}
              <section className="bg-surface-card rounded-xl p-gutter-md shadow-sm border border-outline-soft">
                <h3 className="font-headline text-headline-md text-on-surface mb-1">
                  {t('more.insights.datasetSummary')}
                </h3>
                <p className="font-body text-body-md text-on-surface-muted font-mono-num">
                  {t('more.insights.rows')}: {insights.dataset_summary.row_count} •{' '}
                  {t('more.insights.classes')}: {insights.dataset_summary.class_count} •{' '}
                  {t('more.insights.duplicates')}: {insights.dataset_summary.duplicate_rows}
                </p>
              </section>

              <aside className="bg-yellow-container text-on-yellow-container rounded-lg p-gutter-md font-body text-body-md">
                <p>{t('more.insights.limitations')}</p>
              </aside>
            </>
          )}
        </div>
      )}

      {/* SECTION 4: LANGUAGE & ABOUT (language_about/code.html) */}
      {section === 'about' && (
        <div className="flex flex-col gap-gutter-md">
          <MeadowTitle scene="profile" title={userName || t('account.settings')} subtitle={t('account.settings')}>
            <p>{sessionStorage.getItem('km-profile')?.startsWith('g-') ? t('signin.profile') : t('account.guest')}</p>
            <div className="flex flex-wrap gap-3">
              <button className="account-primary" onClick={onGoToFarm}>{t('nav.farm')} →</button>
              {onSignIn ? <button className="account-primary" onClick={onSignIn}>{t('account.login')}</button>
                : onLogout && <button className="sign-out" onClick={onLogout}>{t('account.logout')}</button>}
            </div>
          </MeadowTitle>

          <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
            <div className="flex items-center gap-gutter-sm">
              <span className="material-symbols-outlined text-primary" aria-hidden="true">
                language
              </span>
              <h3 className="font-headline text-headline-md text-on-surface">
                {t('more.about.languageTitle')}
              </h3>
            </div>
            <p className="font-body text-body-md text-on-surface-muted">
              {t('more.about.languageHelp')}
            </p>
            <div className="language-options grid grid-cols-1 sm:grid-cols-3 gap-gutter-sm pt-1">
              {(
                [
                  ['en', 'English'],
                  ['hi', 'हिन्दी'],
                  ['bn', 'বাংলা'],
                ] as const
              ).map(([code, label]) => (
                <button
                  key={code}
                  type="button"
                  onClick={() => onLanguageChange(code)}
                  className={`min-h-14 rounded-xl font-label text-label-lg transition-colors duration-150 ${
                    currentLang === code
                      ? 'bg-primary text-on-primary shadow-sm'
                      : 'bg-surface text-on-surface border border-outline-soft hover:bg-mint-container'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </section>

          <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
            <div className="flex items-center gap-gutter-sm">
              <span className="material-symbols-outlined text-primary" aria-hidden="true">
                person
              </span>
              <h3 className="font-headline text-headline-md text-on-surface">
                {t('more.about.profileNameTitle')}
              </h3>
            </div>
            <p className="font-body text-body-md text-on-surface-muted">
              {t('more.about.profileNameHelp')}
            </p>
            <form
              onSubmit={async (e) => {
                e.preventDefault()
                const trimmed = settingsName.trim()
                if (!trimmed) return
                try {
                  await onUpdateUserName(trimmed)
                  setSettingsNameMsg(t('more.about.profileNameSaved'))
                } catch {setSettingsNameMsg(t('app.loadError'))}
              }}
              className="flex flex-col sm:flex-row gap-gutter-sm pt-1"
            >
              <input
                type="text"
                maxLength={60}
                value={settingsName}
                onChange={(e) => {
                  setSettingsName(e.target.value)
                  if (settingsNameMsg) setSettingsNameMsg(null)
                }}
                placeholder={t('onboarding.namePlaceholder')}
                className={INPUT_CLS}
              />
              <button
                type="submit"
                disabled={!settingsName.trim()}
                className="min-h-12 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg hover:bg-primary-deep disabled:opacity-50 transition-colors shrink-0"
              >
                {t('more.about.profileNameSaveBtn')}
              </button>
            </form>
            {settingsNameMsg && (
              <p className="font-body text-body-md text-primary flex items-center gap-1.5">
                <span className="material-symbols-outlined text-label-lg" aria-hidden="true">
                  check_circle
                </span>
                <span>{settingsNameMsg}</span>
              </p>
            )}
          </section>

          <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
            <h3 className="font-headline text-headline-md text-on-surface">
              {t('more.about.aboutTitle')}
            </h3>
            <p className="font-body text-body-md text-on-surface-muted text-pretty">
              {t('more.about.aboutBody')}
            </p>
          </section>

          <aside className="bg-yellow-container text-on-yellow-container rounded-lg p-gutter-md font-body text-body-md flex items-start gap-gutter-sm">
            <span className="material-symbols-outlined shrink-0 mt-0.5" aria-hidden="true">
              info
            </span>
            <p>{t('app.disclaimer')}</p>
          </aside>

          <footer lang="en" className="pb-gutter-lg text-center font-body text-body-md text-on-surface-muted">
            Developed and maintained by<br />
            <strong>Sujay Paul</strong> and <strong>Pratap Paul</strong>
          </footer>
        </div>
      )}
    </div>
  )
}
