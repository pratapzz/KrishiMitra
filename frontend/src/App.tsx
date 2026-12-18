import {serviceFetch} from './api/transport'
import { MandiPage } from './pages/MandiPage'
import { locateForWeather } from './location'
import { useCallback, useEffect, useEffectEvent, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from './api/client'
import './meadow.css'
import './meadow-pages.css'
import { GoogleLogin, WelcomePoster } from './components/GoogleLogin'
import { BottomNav } from './components/BottomNav'
import { OnboardingFlow, type OnboardingStep } from './components/OnboardingFlow'
import {
  persistLanguage,
  type SupportedLang,
} from './i18n'
import { AskMitraPage } from './pages/AskMitraPage'
import { HomePage } from './pages/HomePage'
import { MorePage } from './pages/MorePage'
import { MyCropsPage } from './pages/MyCropsPage'
import { MyFarmPage } from './pages/MyFarmPage'
import type {
  CropsSubTab,
  FarmProfile,
  HomeSummary,
  LiveWeatherData,
  ManualWeatherProfile,
  MoreSection,
  NavTab,
  WeatherLocationOption,
} from './types/krishimitra'

function getInitialParams(): {
  tab: NavTab
  sub: CropsSubTab
  sec: MoreSection
  lang?: SupportedLang
} {
  if (typeof window === 'undefined') {
    return { tab: 'home', sub: 'advisor', sec: 'budget' }
  }
  const params = new URLSearchParams(window.location.search)
  const rawTab = params.get('tab')
  const rawSub = params.get('sub')
  const rawSec = params.get('sec')
  const rawLang = params.get('lang')
  const validTabs: NavTab[] = ['home', 'farm', 'crops', 'ask', 'more']
  const validSubs: CropsSubTab[] = ['journey', 'advisor', 'leaf', 'library']
  const validSecs: MoreSection[] = ['budget', 'weather', 'insights', 'about']
  const validLangs: SupportedLang[] = ['bn', 'en', 'hi']

  return {
    tab: rawTab === 'crops' && rawSub === 'leaf' ? 'ask' : validTabs.includes(rawTab as NavTab) ? (rawTab as NavTab) : 'home',
    sub: validSubs.includes(rawSub as CropsSubTab) ? (rawSub as CropsSubTab) : 'advisor',
    sec: validSecs.includes(rawSec as MoreSection) ? (rawSec as MoreSection) : 'budget',
    lang: validLangs.includes(rawLang as SupportedLang) ? (rawLang as SupportedLang) : undefined,
  }
}

const sampleCoords = { lat: 22.72, lon: 88.48 }
const demo = document.querySelector('meta[name="demo"]') !== null

export function App() {
  const [signedIn,setSignedIn] = useState(() => demo || !!sessionStorage.getItem('km-profile'))
  const [resuming,setResuming]=useState(()=>!signedIn&&!new URLSearchParams(location.search).has('signedout'))
  useEffect(()=>{
    if(!resuming)return
    const controller=new AbortController()
    serviceFetch('/api/auth/google/resume',{method:'POST',signal:controller.signal})
      .then(r=>r.ok?r.json():null).then(data=>{
        if(!controller.signal.aborted&&data?.token){
          sessionStorage.setItem('km-profile',data.token)
          setSignedIn(true)
        }
      }).catch(()=>{}).finally(()=>{if(!controller.signal.aborted)setResuming(false)})
    return ()=>controller.abort()
  },[resuming])
  const [showPoster,setShowPoster] = useState(()=>new URLSearchParams(location.search).get('welcome')==='1')
  if(resuming)return <main className="meadow-entry"><img width="84" src="/krishimitra-logo.png?v=mitra" alt="KrishiMitra"/></main>
  if (signedIn && showPoster) return <WelcomePoster onStart={()=>setShowPoster(false)}/>
  if (!signedIn) return <GoogleLogin onLogin={() => setSignedIn(true)} />
  return <FarmApp />
}

async function logout() {
  window.google?.accounts.id.disableAutoSelect()
  await serviceFetch('/api/auth/logout',{method:'POST',keepalive:true,headers:{'X-Demo-Profile':sessionStorage.getItem('km-profile')||''}}).catch(()=>{})
  returnToLogin()
}

function returnToLogin() {
  for (const key of ['km-profile','km-ending','km-ready','km-place','km-weather-town']) sessionStorage.removeItem(key)
  window.location.replace('/?login=1&signedout=1')
}

function FarmApp() {
  const { t, i18n } = useTranslation()
  const [initialParams] = useState(getInitialParams)
  const currentLang = (i18n.language as SupportedLang) || 'en'

  const [userName, setUserName] = useState('')
  const [onboardingStep, setOnboardingStep] = useState<OnboardingStep | 'done'>(() =>
    demo || sessionStorage.getItem('km-ready') ? 'done' : 'language')
  function finishSetup() {
    sessionStorage.setItem('km-ready','1')
    setOnboardingStep('done')
    setActiveTab('home')
    window.scrollTo(0,0)
  }

  // A URL language is an initial choice, not a permanent override.
  const languageInitialized = useRef(false)
  useEffect(() => {
    if (languageInitialized.current || !initialParams.lang) return
    languageInitialized.current = true
    if (initialParams.lang !== i18n.language) {
      i18n.changeLanguage(initialParams.lang)
      persistLanguage(initialParams.lang)
    }
  }, [initialParams.lang, i18n])

  const [activeTab, setActiveTab] = useState<NavTab>(initialParams.tab)
  const [cropsSubTab, setCropsSubTab] = useState<CropsSubTab>(initialParams.sub)
  const [moreSection, setMoreSection] = useState<MoreSection>(initialParams.sec)
  const [cropFilter, setCropFilter] = useState('')
  const [showLeaf,setShowLeaf] = useState(initialParams.tab === 'ask' && initialParams.sub === 'leaf')
  const [autoListenAsk, setAutoListenAsk] = useState(false)

  const [summary, setSummary] = useState<HomeSummary | null>(null)
  const [soil,setSoil] = useState<Record<string,number> | null>(null)
  const [manualWeather, setManualWeather] = useState<ManualWeatherProfile | null>(null)
  const [liveWeather, setLiveWeather] = useState<LiveWeatherData | null>(null)
  const [weatherLoading, setWeatherLoading] = useState<'locating' | 'fetching' | null>(null)
  const [weatherErrorKey, setWeatherError] = useState<string | null>(null)
  const weatherError = weatherErrorKey ? t(weatherErrorKey) : null
  const [lastWeatherUpdatedAt, setLastWeatherUpdatedAt] = useState<string | null>(null)
  const placeLabel = useRef<string | undefined>(demo ? 'Barasat' : undefined)
  const [loadError, setLoadError] = useState<string | null>(null)
  const weatherRequest = useRef(0)
  const autoWeatherAttemptedRef = useRef(false)

  const restored = useRef(false)
  const refreshSummary = useCallback(() => {
    return api.getHomeSummary(currentLang).then((data) => {
      setLoadError(null)
      setSummary(data)
      if(!restored.current && !demo && data.profile && !sessionStorage.getItem('km-ready')){
        if(data.profile.preferred_language && !initialParams.lang) {
          i18n.changeLanguage(data.profile.preferred_language)
          persistLanguage(data.profile.preferred_language)
        }
        sessionStorage.setItem('km-ready','1')
        setOnboardingStep('done')
      }
      restored.current=true
      const profileName = data.profile?.farmer_name?.trim()
      setUserName(profileName ?? '')
    }).catch(() => {
      setLoadError(t('app.loadError'))
    })
  }, [currentLang, t, i18n, initialParams.lang])

  const fetchWeatherByCoords = useCallback(
    async (lat: number, lon: number, langOverride?: SupportedLang) => {
      const request = ++weatherRequest.current
      setWeatherLoading('fetching')
      setWeatherError(null)
      try {
        const live = await api.getLiveWeather(lat, lon, langOverride ?? currentLang)
        if (request !== weatherRequest.current) return
        setLiveWeather(placeLabel.current ? {...live, location_name:placeLabel.current} : live)
        setLastWeatherUpdatedAt(new Date().toISOString())
        if (!langOverride) setManualWeather({
          temperature: live.temperature,
          humidity: live.humidity,
          rainfall: live.rainfall,
        })
      } catch {
        if (request === weatherRequest.current) setWeatherError('home.weatherFallback')
      } finally {
        if (request === weatherRequest.current) setWeatherLoading(null)
      }
    },
    [currentLang],
  )

  const fetchLiveWeather = useCallback(async () => {
    const pending = ++weatherRequest.current
    setWeatherLoading('locating')
    setWeatherError(null)
    try {
      if (!navigator.geolocation) throw new Error('Geolocation unavailable')
      const position = await locateForWeather(navigator.geolocation)
      if (pending !== weatherRequest.current) return
      sessionStorage.removeItem('km-weather-town')
      sessionStorage.removeItem('km-place')
      placeLabel.current = undefined
      setLiveWeather(null)
      setManualWeather(null)
      setLastWeatherUpdatedAt(null)
      await fetchWeatherByCoords(position.coords.latitude,position.coords.longitude)
    } catch (err) {
      if (pending !== weatherRequest.current) return
      const code = (err as GeolocationPositionError)?.code
      const reason = !navigator.geolocation ? 'home.weatherGeoUnsupported' :
        code === 1 ? 'home.weatherGeoDenied' : code === 3 ? 'home.geoTimeout' : 'home.geoUnavailable'
      setWeatherError(reason)
      setWeatherLoading(null)
    }
  }, [fetchWeatherByCoords])

  // Resume automatically when the user enables location in site settings.
  useEffect(() => {
    if (weatherErrorKey !== 'home.weatherGeoDenied' || !navigator.permissions) return
    let active = true
    let permission: PermissionStatus | undefined
    function onChange() {
      if (permission?.state === 'granted') void fetchLiveWeather()
    }
    navigator.permissions.query({ name: 'geolocation' }).then(status => {
      if (!active) return
      permission = status
      status.addEventListener('change', onChange)
    }).catch(() => { /* Some browsers only support an explicit retry. */ })
    return () => {
      active = false
      permission?.removeEventListener('change', onChange)
    }
  }, [weatherErrorKey, fetchLiveWeather])

  const handleSelectManualLocation = useCallback(
    async (loc: WeatherLocationOption) => {
      sessionStorage.setItem('km-weather-town',JSON.stringify(loc))
      placeLabel.current = loc.display_name
      setLiveWeather(null)
      setManualWeather(null)
      await fetchWeatherByCoords(loc.latitude, loc.longitude)
    },
    [fetchWeatherByCoords],
  )

  useEffect(() => {
    refreshSummary()
  }, [refreshSummary])

  function refreshWeather(){
    const chosen = sessionStorage.getItem('km-weather-town')
    if(chosen && !demo) return handleSelectManualLocation(JSON.parse(chosen))
    return fetchLiveWeather()
  }
  // Use the latest language when onboarding finishes, without restarting GPS on language changes.
  const startWeather = useEffectEvent(() => {
    if (demo) void fetchWeatherByCoords(sampleCoords.lat,sampleCoords.lon)
    else void refreshWeather()
  })

  useEffect(() => {
    if (summary && onboardingStep === 'done' && !autoWeatherAttemptedRef.current) {
      autoWeatherAttemptedRef.current = true
      startWeather()
    }
  }, [onboardingStep,summary])

  const handleLanguageChange = async (lang: SupportedLang) => {
    i18n.changeLanguage(lang)
    persistLanguage(lang)
    if (liveWeather && !weatherLoading) {
      fetchWeatherByCoords(liveWeather.latitude, liveWeather.longitude, lang)
    }
    if (summary?.profile && summary.profile.preferred_language !== lang) {
      try {
        const updated = await api.saveFarm({
          farmer_name: summary.profile.farmer_name,
          village: summary.profile.village,
          district: summary.profile.district,
          state: summary.profile.state,
          preferred_language: lang,
          land_area: summary.profile.land_area,
          land_unit: summary.profile.land_unit,
          soil_type: summary.profile.soil_type,
          irrigation_availability: summary.profile.irrigation_availability,
          budget_inr: summary.profile.budget_inr,
          previous_crop: summary.profile.previous_crop,
          current_season: summary.profile.current_season,
        })
        setSummary((prev) => (prev ? { ...prev, profile: updated.profile } : prev))
      } catch {
        // localStorage and i18next persist selection cleanly even if offline
      }
    }
  }

  const handleUpdateUserName = async (newName: string) => {
    const cleaned = newName.trim()
    if (!cleaned) return
    const updated = await api.saveFarm({
      ...(summary?.profile ?? {village:'',district:'',state:'',land_area:0,land_unit:'bigha',
        soil_type:'Unknown / Not Tested',irrigation_availability:'Unknown',budget_inr:0,
        previous_crop:'',current_season:'Kharif (Monsoon)'}),
      farmer_name: cleaned,preferred_language:currentLang,
    })
    setUserName(updated.profile.farmer_name)
    setSummary(prev=>prev ? {...prev,profile:updated.profile}:prev)
  }

  const handleNavigate = (
    tab: NavTab,
    cropsSub?: CropsSubTab,
    moreSec?: MoreSection,
    libraryFilter?: string,
  ) => {
    const leaf = tab === 'crops' && cropsSub === 'leaf'
    setActiveTab(leaf ? 'ask' : tab)
    setShowLeaf(leaf)
    if (cropsSub && !leaf) setCropsSubTab(cropsSub)
    if (moreSec) setMoreSection(moreSec)
    if (tab !== 'crops' || libraryFilter) setCropFilter(libraryFilter ?? '')
    window.scrollTo({ top: 0, behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' })
  }

  const [savedFarm,setSavedFarm]=useState(false)
  useEffect(()=>{
    if(!savedFarm) return
    const timer=setTimeout(()=>setSavedFarm(false),3500)
    return ()=>clearTimeout(timer)
  },[savedFarm])
  const handleFarmSaved = (profile: FarmProfile) => {
    setSavedFarm(true)
    if (profile.farmer_name?.trim()) {
      setUserName(profile.farmer_name.trim())

    }
    setSummary((prev) => (prev ? { ...prev, profile } : prev))
    refreshSummary()
  }

  if (onboardingStep === 'language') return (
    <OnboardingFlow onPreviewLanguage={lang => { i18n.changeLanguage(lang); persistLanguage(lang,false) }}
      onConfirmLanguage={lang => {
        i18n.changeLanguage(lang)
        persistLanguage(lang,true)
        setOnboardingStep('farm')
        window.scrollTo(0,0)
      }} />
  )
  if (onboardingStep === 'farm') return (
    <div className="meadow-setup"><main className="setup-farm">
      <div className="setup-tools">
        <button onClick={() => setOnboardingStep('language')}>← {t('account.change')}</button>
        <button onClick={finishSetup}>{t('account.skip')} →</button>
      </div>
      <p className="mb-3">{t('planner.step',{number:2})}</p>
      {summary ? <MyFarmPage setup profile={summary.profile} currentLang={currentLang}
        defaultUserName={userName} onLanguageChange={lang => { i18n.changeLanguage(lang);persistLanguage(lang) }}
        onSaved={profile => {handleFarmSaved(profile);finishSetup()}} /> :
        <p>{loadError || t('app.loading')}</p>}
    </main></div>
  )

  const cropsPanel = (section: CropsSubTab) => summary && (
    <MyCropsPage soil={soil} onSoil={setSoil}
      subTab={section}
      onSubTabChange={next=>handleNavigate('crops', next)}
      farmProfile={summary.profile}
      manualWeather={manualWeather}
      datasetMedians={summary.dataset_medians}
      selectedCropFilter={cropFilter}
      onFilterChange={setCropFilter}
      onGoToFarm={() => handleNavigate('farm')}
      onJourneyChanged={refreshSummary}
      currentLang={currentLang}
    />
  )

  return (
    <div data-screen={activeTab} className="farm-shell bg-surface text-on-surface font-body min-h-screen flex flex-col">
      {/* Stitch Sticky Top App Bar */}
      <header className="sticky top-0 z-30 bg-surface border-b border-outline-soft">
        <div className="max-w-6xl mx-auto px-gutter-md py-gutter-sm flex items-center justify-between gap-gutter-sm">
          <button
            type="button"
            onClick={() => handleNavigate('home')}
            className="flex items-center gap-gutter-sm text-left"
          >
            <img
              src="/krishimitra-logo.png?v=mitra"
              alt={t('app.name')}
              className="w-10 h-10 rounded-full object-cover border border-outline-soft shrink-0"
            />
            <div>
              <h1 className="font-headline text-headline-md text-on-surface leading-tight">
                {t('app.name')}
              </h1>
              <p className="font-body text-label-sm text-on-surface-muted">
                {demo ? t('app.demo') : t('app.subtitle')}
              </p>
            </div>
          </button>

          <div
            className="header-controls flex shrink-0 items-center gap-1 bg-surface-card p-1 rounded-full border border-outline-soft shadow-sm"
            role="group"
            aria-label={t('more.about.languageTitle')}
          >
            {(
              [
                ['en', 'EN'],
                ['hi', 'हि'],
                ['bn', 'বা'],
              ] as const
            ).map(([code, shortLbl]) => (
              <button
                key={code}
                type="button"
                onClick={() => handleLanguageChange(code)}
                className={`px-2.5 py-1 rounded-full font-label text-label-sm transition-colors duration-150 ${
                  currentLang === code
                    ? 'bg-primary text-on-primary'
                    : 'text-on-surface-muted hover:bg-mint-container'
                }`}
              >
                {shortLbl}
              </button>
            ))}
            <button type="button" aria-label={t('account.settings')} title={t('account.settings')}
              className="settings-wheel" onClick={()=>handleNavigate('more',undefined,'about')}>
              <span aria-hidden="true" className="material-symbols-outlined">settings</span>
            </button>
          </div>
        </div>
      </header>

      {/* Stitch Main Content Container */}
      <main className="flex-1 w-full max-w-6xl mx-auto px-gutter-md pt-gutter-md pb-28 flex flex-col gap-gutter-lg">
        {savedFarm && <div className="save-toast" role="status">✓ {t('farm.savedSuccess')}</div>}
        {loadError && (
          <div className="bg-surface-card rounded-xl p-gutter-lg shadow-sm border border-outline-soft text-center flex flex-col items-center gap-gutter-md">
            <p className="font-title text-title-md text-error">{loadError}</p>
            <button
              type="button"
              onClick={() => { setLoadError(null); refreshSummary() }}
              className="min-h-12 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg hover:bg-primary-deep transition-colors"
            >
              {t('app.retry')}
            </button>
          </div>
        )}

        {!loadError && !summary && (
          <div className="bg-surface-card rounded-xl p-gutter-lg shadow-sm border border-outline-soft text-center font-title text-title-md text-primary">
            {t('app.loading')}
          </div>
        )}

        {summary && (
          <>
            {activeTab === 'mandi' && <MandiPage summary={summary}/>}
            {activeTab === 'home' && (
              <HomePage
                summary={summary}
                userName={userName}
                currentLang={currentLang}
                liveWeather={liveWeather}
                weatherLoading={weatherLoading}
                weatherError={weatherError}
                lastWeatherUpdatedAt={lastWeatherUpdatedAt}
                onUseGps={fetchLiveWeather}
                onFetchLiveWeather={refreshWeather}
                onSelectManualLocation={handleSelectManualLocation}
                onNavigate={handleNavigate}
                onStartVoiceFromHome={() => {
                  setAutoListenAsk(true)
                  handleNavigate('ask')
                }}
              />
            )}

            {activeTab === 'farm' && (
              <MyFarmPage
                profile={summary.profile}
                defaultUserName={userName}
                currentLang={currentLang}
                onLanguageChange={lang => { i18n.changeLanguage(lang);persistLanguage(lang) }}
                onSaved={profile => {handleFarmSaved(profile);handleNavigate('more',undefined,'about')}}
              />
            )}

            {activeTab === 'crops' && cropsPanel(cropsSubTab)}
            {activeTab === 'ask' && (
              <AskMitraPage forecast={liveWeather?.forecast} soil={soil} weather={manualWeather} medians={summary.dataset_medians} key={currentLang}
                currentLang={currentLang}
                autoListenOnOpen={autoListenAsk}
                onConsumedAutoListen={() => setAutoListenAsk(false)}
                onVoiceNavigate={handleNavigate}
                showLeaf={showLeaf} onModeChange={setShowLeaf}
              >
                {cropsPanel('leaf')}
              </AskMitraPage>
            )}

            {activeTab === 'more' && (
              <MorePage onLogout={demo ? undefined : logout}
                onSignIn={!demo && sessionStorage.getItem('km-profile') === localStorage.getItem('km-guest') ? returnToLogin : undefined}
                section={moreSection}
                onSectionChange={setMoreSection}
                currentLang={currentLang}
                userName={userName}
                onUpdateUserName={handleUpdateUserName}
                onLanguageChange={handleLanguageChange}
                manualWeather={manualWeather}
                liveWeather={liveWeather}
                weatherLoading={!!weatherLoading}
                weatherError={weatherError}
                onFetchLiveWeather={fetchLiveWeather}
                datasetMedians={summary.dataset_medians}
                onApplyWeather={(w) => {
                  weatherRequest.current++
                  setWeatherLoading(null)
                  setManualWeather(w)
                  handleNavigate('crops', 'advisor')
                }}
                onGoToFarm={() => handleNavigate('farm')}
                onBudgetChanged={refreshSummary}
              />
            )}
          </>
        )}
      </main>

      <BottomNav activeTab={activeTab}
        onSelect={tab=>handleNavigate(tab,tab==='crops'?'advisor':undefined)} />
    </div>
  )
}

export default App
