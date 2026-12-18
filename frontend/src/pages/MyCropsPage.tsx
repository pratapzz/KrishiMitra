import { consult, availability, refreshUsage } from '../api/gemini'
import { MeadowTitle } from '../components/MeadowTitle'
import bounds from '../bounds.json'
import React, { useCallback, useEffect, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../api/client'
import { useVoiceAssistant } from '../hooks/useVoiceAssistant'
import type { SupportedLang } from '../i18n'
import type {
  CropJourney,
  CropLibraryItem,
  CropsSubTab,
  FarmProfile,
  LeafCheckResponse,
  ManualWeatherProfile,
  PersonalizedAdviceResponse,
} from '../types/krishimitra'

interface MyCropsPageProps {
  onSoil: (soil: Record<string, number> | null) => void
  soil: Record<string, number> | null
  subTab: CropsSubTab
  onSubTabChange: (tab: CropsSubTab) => void
  farmProfile: FarmProfile | null
  manualWeather: ManualWeatherProfile | null
  datasetMedians: Record<string, number>
  selectedCropFilter: string
  onFilterChange: (term: string) => void
  onGoToFarm: () => void
  onJourneyChanged: () => void
  currentLang: SupportedLang
}

const FEATURES = ['N', 'P', 'K', 'temperature', 'humidity', 'ph', 'rainfall'] as const
const EVENT_TYPES = [
  'Sowing',
  'Watering',
  'Fertilizer',
  'Growth Observation',
  'Problem Noticed',
  'Harvest',
  'Other',
] as const

const INPUT_CLS =
  'w-full min-h-12 px-gutter-md py-gutter-sm rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-body text-body-lg'

const crops = 'apple banana blackgram chickpea coconut coffee cotton grapes jute kidneybeans lentil maize mango mothbeans mungbean muskmelon orange papaya pigeonpeas pomegranate rice watermelon'.split(' ')

function CropPhoto({crop}: {crop: string}) {
  const index = crops.indexOf(crop)
  if (index < 0) return null
  return <div aria-hidden="true" className="crop-photo">
    <div style={{backgroundPosition: (index % 4) * 100 / 3 + '% ' + Math.floor(index / 4) * 20 + '%'}} />
  </div>
}

const MONO_INPUT_CLS =
  'w-full min-h-12 px-gutter-md rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-mono-num text-mono-md'

export const MyCropsPage: React.FC<MyCropsPageProps> = ({
  onSoil, soil,
  subTab,
  onSubTabChange,
  farmProfile,
  manualWeather,
  datasetMedians,
  selectedCropFilter: searchTerm,
  onFilterChange: setSearchTerm,
  onGoToFarm,
  onJourneyChanged,
  currentLang,
}) => {
  const { t } = useTranslation()
  const activeTabBtnRef = useRef<HTMLButtonElement | null>(null)

  useEffect(() => {
    activeTabBtnRef.current?.scrollIntoView({ inline: 'center', block: 'nearest' })
  }, [subTab])

  // Crop Journey state
  const [journeys, setJourneys] = useState<CropJourney[]>([])
  const [profileExists, setProfileExists] = useState(true)
  const [selectedJourneyId, setSelectedJourneyId] = useState<number | null>(null)
  const [newCropName, setNewCropName] = useState('')
  const [newSowDate, setNewSowDate] = useState(() => new Date().toISOString().slice(0, 10))
  const [newArea, setNewArea] = useState('1')
  const [newSeedInfo, setNewSeedInfo] = useState('')
  const [newNotes, setNewNotes] = useState('')
  const [evType, setEvType] = useState<string>('Watering')
  const [evDate, setEvDate] = useState(() => new Date().toISOString().slice(0, 10))
  const [evTitle, setEvTitle] = useState('')
  const [evDetails, setEvDetails] = useState('')
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null)
  const [journeyError, setJourneyError] = useState<string | null>(null)

  // Crop Advisor state
  const [initialInputs] = useState<Record<string, string>>({
    N: String(soil?.N ?? ''),
    P: String(soil?.P ?? ''),
    K: String(soil?.K ?? ''),
    temperature: String(manualWeather?.temperature ?? datasetMedians.temperature ?? 25.6),
    humidity: String(manualWeather?.humidity ?? datasetMedians.humidity ?? 80.47),
    ph: String(soil?.ph ?? ''),
    rainfall: String(soil?.rainfall ?? ''),
  })
  // Follow incoming weather until the first edit, example, reset or prediction.
  const [draftInputs, setAdvisorInputs] = useState<Record<string, string> | null>(null)
  const advisorInputs = draftInputs ?? (manualWeather ? {
    ...initialInputs,
    temperature: String(manualWeather.temperature),
    humidity: String(manualWeather.humidity),

  } : initialInputs)
  const resultRef = useRef<HTMLDivElement>(null)
  const soilFields = useRef(new Set(Object.keys(soil ?? {})))
  const [exampleCursor, setExampleCursor] = useState(0)
  const [loadedNote, setLoadedNote] = useState<string | null>(null)
  const [advice, setAdvice] = useState<PersonalizedAdviceResponse | null>(null)
  const [advisorError, setAdvisorError] = useState<string | null>(null)
  const [predicting, setPredicting] = useState(false)

  // Crop Library state
  const [libraryError, setLibraryError] = useState(false)
  const [library, setLibrary] = useState<CropLibraryItem[]>([])

  // Leaf & Pest Check state
  const leafVoice = useVoiceAssistant(currentLang)
  const [leafCrop, setLeafCrop] = useState('')
  const [leafSymptoms, setLeafSymptoms] = useState('')
  const [lastTranscript, setLastTranscript] = useState(leafVoice.transcript)
  if (lastTranscript !== leafVoice.transcript) {
    setLastTranscript(leafVoice.transcript)
    if (leafVoice.transcript) setLeafSymptoms(leafVoice.transcript)
  }
  const [leafPhotoName, setLeafPhotoName] = useState<string | null>(null)
  const [leafPhotoPreview, setLeafPhotoPreview] = useState<string | null>(null)
  const [leafResult, setLeafResult] = useState<LeafCheckResponse | null>(null)
  const [leafError, setLeafError] = useState<string | null>(null)
  const [leafSavedMsg, setLeafSavedMsg] = useState<string | null>(null)

  const [checking,setChecking] = useState(false)
  const [autoReview,setAutoReview] = useState(true)
  const focusLeafPanel = useRef(false)
  async function choosePhoto(e:React.ChangeEvent<HTMLInputElement>){
    const file=e.currentTarget.files?.[0]
    if(!file) return
    e.currentTarget.value=''
    setChecking(true)
    setLeafError(null)
    setLeafResult(null)
    setLeafSavedMsg(null)
    setLeafPhotoPreview(null)
    setLeafPhotoName(null)
    try {
      if(file.size>16000000) throw Error()
      const bitmap=await createImageBitmap(file)
      const canvas=document.createElement('canvas')
      const scale=Math.min(1,1024/Math.max(bitmap.width,bitmap.height))
      canvas.width=bitmap.width*scale
      canvas.height=bitmap.height*scale
      canvas.getContext('2d')!.drawImage(bitmap,0,0,canvas.width,canvas.height)
      bitmap.close()
      if(Math.min(canvas.width,canvas.height)<96) throw Error()
      setLeafPhotoPreview(canvas.toDataURL('image/jpeg',.9))
      setLeafPhotoName(file.name)
    } catch {setLeafError(t('crops.leaf.badPhoto'))}
    finally {setChecking(false)}
  }

  const loadJourneys = useCallback(() => {
    return api.listJourneys().then((res) => {
      setProfileExists(res.profile_exists)
      setJourneys(res.journeys)
      if (res.journeys.length > 0) {
        setSelectedJourneyId((prev) => prev ?? res.journeys[0].id)
      }
    }).catch((err) => {
      setJourneyError(err instanceof Error ? err.message : t('app.loadError'))
    })
  }, [t])

  useEffect(() => {
    if (subTab === 'journey' || subTab === 'leaf') {
      loadJourneys()
    } else if (subTab === 'library') {
      api.getCrops(currentLang).then((r) => { setLibrary(r.crops); setLibraryError(false) }).catch(() => setLibraryError(true))
    }
  }, [subTab, currentLang, loadJourneys])

  useEffect(() => {
    if (!advice || advice.ml_result.cleaned_features === undefined) return
    const payload: Record<string, number | string> = {
      ...advice.ml_result.cleaned_features,
      lang: currentLang,
    }
    api.predictCrop(payload).then(setAdvice).catch(() => {})
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentLang])

  async function reviewPhoto(local:LeafCheckResponse, image?:string):Promise<LeafCheckResponse>{
    if(!image || !autoReview || local.assessment==='match') return local
    try {
      await refreshUsage()
      if(availability('leaf')!=='ready') return local
      const opinion=await consult(JSON.stringify({crop:leafCrop,symptoms:leafSymptoms}),currentLang,image,undefined,true)
      if(opinion.kind==='outside'||!opinion.answer.trim())return local
      const steps=opinion.steps.map(step=>step.trim()).filter(Boolean)
      return {...local, reviewed:true, summary:opinion.answer.trim(),
        next_steps:steps.length ? steps : local.next_steps}
    } catch {
      return local
    }
  }

  // A language change must never trigger another paid photo review.
  useEffect(() => {
    if (!leafResult || leafResult.reviewed || leafResult.lang===currentLang) return
    let active=true
    api.checkLeafObservation({image:leafPhotoPreview?.split(',')[1],crop_name:leafCrop,
      symptoms:leafSymptoms,has_image:Boolean(leafPhotoName),lang:currentLang})
      .then(result=>{if(active)setLeafResult(previous=>previous===leafResult?result:previous)})
      .catch(()=>{})
    return ()=>{active=false}
  }, [currentLang,leafResult,leafPhotoPreview,leafCrop,leafSymptoms,leafPhotoName])

  const leafPanel = useCallback((node:HTMLElement|null)=>{
    if (!node || !focusLeafPanel.current) return
    focusLeafPanel.current=false
    node.focus({preventScroll:true})
    node.closest('.leaf-workspace')?.scrollIntoView({block:'start',behavior:'instant'})
  },[])

  const handleCreateJourney = async (e: React.FormEvent) => {
    e.preventDefault()
    setJourneyError(null)
    try {
      const res = await api.createJourney({
        crop_name: newCropName,
        sowing_date: newSowDate,
        land_area: Number(newArea) || 0,
        land_unit: farmProfile?.land_unit || 'bigha',
        seed_info: newSeedInfo,
        notes: newNotes,
        language: currentLang,
      })
      setNewCropName('')
      setNewSeedInfo('')
      setNewNotes('')
      setSelectedJourneyId(res.journey.id)
      await loadJourneys()
      onJourneyChanged()
    } catch (err) {
      setJourneyError(err instanceof Error ? err.message : t('app.loadError'))
    }
  }

  const handleAddEvent = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedJourneyId) return
    setJourneyError(null)
    try {
      await api.addTimelineEvent(selectedJourneyId, {
        event_date: evDate,
        event_type: evType,
        title: evTitle,
        details: evDetails,
        language: currentLang,
      })
      setEvTitle('')
      setEvDetails('')
      await loadJourneys()
      onJourneyChanged()
    } catch (err) {
      setJourneyError(err instanceof Error ? err.message : t('app.loadError'))
    }
  }

  const handleMarkHarvested = async (journey: CropJourney) => {
    try {
      await api.updateJourney(journey.id, {
        status: 'Harvested',
        harvest_date: new Date().toISOString().slice(0, 10),
        notes: journey.notes,
      })
    } catch (err) {
      setConfirmDeleteId(null)
      setJourneyError(err instanceof Error ? err.message : t('app.loadError'))
      return
    }
    await loadJourneys()
    onJourneyChanged()
  }

  const handleConfirmDelete = async () => {
    if (confirmDeleteId === null) return
    try {
      await api.deleteJourney(confirmDeleteId)
    } catch (err) {
      setConfirmDeleteId(null)
      setJourneyError(err instanceof Error ? err.message : t('app.loadError'))
      return
    }
    setConfirmDeleteId(null)
    setSelectedJourneyId(null)
    await loadJourneys()
    onJourneyChanged()
  }

  const handleLoadExample = async () => {
    setAdvisorError(null)
    try {
      const ex = await api.getAdvisorExample(exampleCursor)
      const nextInputs: Record<string, string> = {}
      FEATURES.forEach((f) => {
        nextInputs[f] = String(ex.inputs[f])
      })
      setAdvice(null)
      soilFields.current.clear()
      setAdvisorInputs(nextInputs)
      setExampleCursor((c) => c + 1)
      setLoadedNote(
        t('crops.advisor.loadedNote', {
          index: ex.row_index,
          label: t(`crops.names.${ex.dataset_label}`, { defaultValue: ex.dataset_label }),
        }),
      )
    } catch (err) {
      setAdvisorError(err instanceof Error ? err.message : t('app.loadError'))
    }
  }

  const handleResetAdvisor = () => {
    const resetMap: Record<string, string> = {}
    FEATURES.forEach((f) => {
      resetMap[f] = ''
    })
    soilFields.current.clear()
    setAdvisorInputs(resetMap)
    setAdvice(null)
    setLoadedNote(null)
    setAdvisorError(null)
  }

  const handlePredict = async (e: React.FormEvent) => {
    e.preventDefault()
    setAdvisorError(null)
    const numericPayload: Record<string, number | string> = { lang: currentLang }
    for (const f of FEATURES) {
      const val = Number(advisorInputs[f])
      if (!/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(advisorInputs[f]?.trim()) || !Number.isFinite(val)) {
        setAdvisorError(t('crops.advisor.validationError'))
        return
      }
      const [low,high] = bounds[f]
      if(val<low || val>high){
        setAdvisorError(t('crops.advisor.features.'+f)+' · '+t('account.range',{low,high}))
        return
      }
      numericPayload[f] = val
    }
    setAdvisorInputs(advisorInputs)
    setPredicting(true)
    try {
      const res = await api.predictCrop(numericPayload)
      const keys = ['N','P','K','ph','rainfall']
      onSoil(keys.every(k => soilFields.current.has(k)) ?
        Object.fromEntries(keys.map(k => [k, Number(numericPayload[k])])) : null)
      setAdvice(res)
      requestAnimationFrame(() => {
        resultRef.current?.focus({preventScroll:true})
        window.scrollTo({top:0,behavior:'instant'})
      })
    } catch (err) {
      setAdvisorError(err instanceof Error ? err.message : t('crops.advisor.validationError'))
    } finally {
      setPredicting(false)
    }
  }

  const ranked = advice?.ml_result.top_predictions.filter(p => (p.probability ?? 1) > 0) ?? []
  const matches = [...ranked, ...(advice?.nearest_crops ?? [])
    .filter(crop => !ranked.some(p => p.crop === crop))
    .map(crop => ({crop, probability: null}))].slice(0, 3)

  const activeJourney = journeys.find((j) => j.id === selectedJourneyId) || journeys[0] || null
  const filteredLibrary = library.filter((item) => {
    const q = searchTerm.trim().toLowerCase()
    if (!q) return true
    const localizedName = t(`crops.names.${item.label}`, {
      defaultValue: item.display_name,
    }).toLowerCase()
    return (
      item.label.toLowerCase().includes(q) ||
      item.display_name.toLowerCase().includes(q) ||
      localizedName.includes(q) ||
      item.scientific_name.toLowerCase().includes(q)
    )
  })

  return (
    <div className="flex flex-col gap-gutter-md">
      {subTab !== 'leaf' && (
      <div className="meadow-tabs bg-surface-card rounded-full p-1 border border-outline-soft shadow-sm overflow-x-auto no-scrollbar">
        <div
          role="tablist"
          aria-label={t('crops.title')}
          className="flex items-center gap-1 min-w-max md:grid md:min-w-0 md:grid-cols-3"
        >
          {(
            [
              ['advisor', 'auto_awesome', 'crops.tabs.advisor'],
              ['journey', 'calendar_month', 'crops.tabs.journey'],
              ['library', 'menu_book', 'crops.tabs.library'],
            ] as const
          ).map(([id, symbol, labelKey]) => {
            const active = subTab === id
            return (
              <button
                key={id}
                ref={active ? activeTabBtnRef : null}
                type="button"
                role="tab"
                aria-selected={active}
                onClick={() => onSubTabChange(id)}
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
      </div>)}

      {/* ================================================================
          SUBTAB 1: CROP TIMELINE (crop_timeline/code.html)
      ================================================================ */}
      {subTab === 'journey' && (
        <div className="flex flex-col gap-gutter-md">
          <MeadowTitle scene="guide" title={t('crops.journey.title')} subtitle={t('crops.journey.subtitle')} />

          {!profileExists ? (
            <div className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col items-start gap-gutter-md">
              <p className="font-body text-body-lg text-on-surface">{t('crops.journey.needFarm')}</p>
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
              <form
                onSubmit={handleCreateJourney}
                className="bg-surface-card text-on-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md"
              >
                <div className="flex items-center gap-gutter-sm">
                  <span className="material-symbols-outlined text-primary" aria-hidden="true">
                    add_circle
                  </span>
                  <h3 className="font-headline text-headline-md text-on-surface">
                    {t('crops.journey.addTitle')}
                  </h3>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
                  <label className="flex flex-col gap-gutter-xs">
                    <span className="font-label text-label-md text-on-surface">
                      {t('crops.journey.cropName')}
                    </span>
                    <input
                      type="text"
                      required
                      value={newCropName}
                      onChange={(e) => setNewCropName(e.target.value)}
                      placeholder={t('crops.journey.cropNamePlaceholder')}
                      className={INPUT_CLS}
                    />
                  </label>

                  <label className="flex flex-col gap-gutter-xs">
                    <span className="font-label text-label-md text-on-surface">
                      {t('crops.journey.sowingDate')}
                    </span>
                    <input
                      type="date"
                      required
                      value={newSowDate}
                      onChange={(e) => setNewSowDate(e.target.value)}
                      className={MONO_INPUT_CLS}
                    />
                  </label>

                  <label className="flex flex-col gap-gutter-xs">
                    <span className="font-label text-label-md text-on-surface">
                      {t('crops.journey.landArea')} ({t(`farm.units.${farmProfile?.land_unit || 'bigha'}`)})
                    </span>
                    <input
                      type="number"
                      min="0"
                      step="0.1"
                      value={newArea}
                      onChange={(e) => setNewArea(e.target.value)}
                      className={MONO_INPUT_CLS}
                    />
                  </label>

                  <label className="flex flex-col gap-gutter-xs">
                    <span className="font-label text-label-md text-on-surface">
                      {t('crops.journey.seedInfo')}
                    </span>
                    <input
                      type="text"
                      value={newSeedInfo}
                      onChange={(e) => setNewSeedInfo(e.target.value)}
                      placeholder={t('crops.journey.seedPlaceholder')}
                      className={INPUT_CLS}
                    />
                  </label>

                  <label className="flex flex-col gap-gutter-xs md:col-span-2">
                    <span className="font-label text-label-md text-on-surface">
                      {t('crops.journey.notes')}
                    </span>
                    <input
                      type="text"
                      value={newNotes}
                      onChange={(e) => setNewNotes(e.target.value)}
                      placeholder={t('crops.journey.notesPlaceholder')}
                      className={INPUT_CLS}
                    />
                  </label>
                </div>

                {journeyError && (
                  <p className="font-label text-label-md text-error">{journeyError}</p>
                )}

                <button
                  type="submit"
                  className="w-full min-h-14 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep transition-colors duration-150"
                >
                  {t('crops.journey.createBtn')}
                </button>
              </form>

              {journeys.length === 0 ? (
                <section className="bg-surface-card rounded-xl p-gutter-lg shadow-sm border border-outline-soft text-center flex flex-col items-center gap-gutter-sm">
                  <div className="w-12 h-12 rounded-full bg-yellow-container text-on-yellow-container flex items-center justify-center">
                    <span className="material-symbols-outlined" aria-hidden="true">
                      potted_plant
                    </span>
                  </div>
                  <p className="font-body text-body-md text-on-surface-muted">
                    {t('crops.journey.empty')}
                  </p>
                </section>
              ) : (
                <div className="flex flex-col gap-gutter-md">
                  {/* Horizontal journey chips */}
                  <div className="flex flex-wrap gap-gutter-sm">
                    {journeys.map((j) => (
                      <button
                        key={j.id}
                        type="button"
                        onClick={() => setSelectedJourneyId(j.id)}
                        className={`min-h-11 rounded-full px-gutter-md py-1.5 font-label text-label-md border transition-colors ${
                          activeJourney?.id === j.id
                            ? 'border-primary bg-primary text-on-primary shadow-sm'
                            : 'border-outline-soft bg-surface-card text-on-surface hover:bg-mint-container'
                        }`}
                      >
                        {j.crop_name} (
                        {t(`crops.journey.statuses.${j.status}`, { defaultValue: j.status })})
                      </button>
                    ))}
                  </div>

                  {activeJourney && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
                      <div className="flex flex-col gap-gutter-md">
                        {/* Stitch Populated Crop Card with 4-stage pipeline */}
                        <section className="bg-surface-card rounded-xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md">
                          <div className="flex items-start justify-between gap-2">
                            <div>
                              <h4 className="font-headline text-headline-md text-on-surface">
                                {activeJourney.crop_name}
                                {activeJourney.seed_info ? ` (${activeJourney.seed_info})` : ''}
                              </h4>
                              <p className="font-body text-body-md text-on-surface-muted font-mono-num">
                                {activeJourney.land_area}{' '}
                                {t(`farm.units.${activeJourney.land_unit}`, {
                                  defaultValue: activeJourney.land_unit,
                                })}{' '}
                                • {t('crops.journey.sowedOn')}: {activeJourney.sowing_date}
                              </p>
                            </div>
                            <span className="px-gutter-sm py-1 rounded-full bg-mint-container text-on-mint-container font-label text-label-sm shrink-0">
                              {t(`crops.journey.statuses.${activeJourney.status}`, {
                                defaultValue: activeJourney.status,
                              })}
                            </span>
                          </div>

                          {/* Stitch 4-stage pipeline */}
                          <div className="grid grid-cols-4 gap-2 pt-2 border-t border-outline-soft text-center">
                            <div className="p-2 rounded-md bg-primary text-on-primary font-label text-label-sm">
                              {t('crops.journey.stages.seedling')}
                            </div>
                            <div
                              className={`p-2 rounded-md font-label text-label-sm ${
                                activeJourney.status === 'Active' || activeJourney.status === 'Harvested'
                                  ? 'bg-mint-container text-primary'
                                  : 'bg-surface text-on-surface-muted'
                              }`}
                            >
                              {t('crops.journey.stages.growing')}
                            </div>
                            <div
                              className={`p-2 rounded-md font-label text-label-sm ${
                                activeJourney.status === 'Harvested'
                                  ? 'bg-mint-container text-primary'
                                  : 'bg-surface text-on-surface-muted'
                              }`}
                            >
                              {t('crops.journey.stages.flowering')}
                            </div>
                            <div
                              className={`p-2 rounded-md font-label text-label-sm ${
                                activeJourney.status === 'Harvested'
                                  ? 'bg-primary text-on-primary'
                                  : 'bg-surface text-on-surface-muted'
                              }`}
                            >
                              {t('crops.journey.stages.harvest')}
                            </div>
                          </div>

                          {activeJourney.harvest_date && (
                            <p className="font-label text-label-md text-primary font-mono-num">
                              {t('crops.journey.harvestOn')}: {activeJourney.harvest_date}
                            </p>
                          )}

                          <div className="flex flex-wrap gap-gutter-sm">
                            {activeJourney.status !== 'Harvested' && (
                              <button
                                type="button"
                                onClick={() => handleMarkHarvested(activeJourney)}
                                className="min-h-11 px-gutter-md rounded-full bg-primary text-on-primary font-label text-label-md hover:bg-primary-deep transition-colors"
                              >
                                {t('crops.journey.markHarvested')}
                              </button>
                            )}
                            <button
                              type="button"
                              onClick={() => setConfirmDeleteId(activeJourney.id)}
                              className="inline-flex items-center gap-1.5 min-h-11 px-gutter-md rounded-full border border-outline-soft bg-surface text-error font-label text-label-md hover:bg-error/10 transition-colors"
                            >
                              <span className="material-symbols-outlined text-title-md" aria-hidden="true">
                                delete
                              </span>
                              <span>{t('app.delete')}</span>
                            </button>
                          </div>
                        </section>

                        {/* Add Timeline Activity Form */}
                        <form
                          onSubmit={handleAddEvent}
                          className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm"
                        >
                          <h3 className="font-headline text-headline-md text-on-surface">
                            {t('crops.journey.addEventTitle')}
                          </h3>
                          <div className="grid grid-cols-2 gap-gutter-sm">
                            <select
                              value={evType}
                              onChange={(e) => setEvType(e.target.value)}
                              className={INPUT_CLS}
                            >
                              {EVENT_TYPES.map((et) => (
                                <option key={et} value={et}>
                                  {t(`crops.journey.events.${et}`)}
                                </option>
                              ))}
                            </select>
                            <input
                              type="date"
                              value={evDate}
                              onChange={(e) => setEvDate(e.target.value)}
                              className={MONO_INPUT_CLS}
                            />
                          </div>
                          <input
                            type="text"
                            required
                            value={evTitle}
                            onChange={(e) => setEvTitle(e.target.value)}
                            placeholder={t('crops.journey.eventTitlePlaceholder')}
                            className={INPUT_CLS}
                          />
                          <input
                            type="text"
                            value={evDetails}
                            onChange={(e) => setEvDetails(e.target.value)}
                            placeholder={t('crops.journey.notesPlaceholder')}
                            className={INPUT_CLS}
                          />
                          <button
                            type="submit"
                            className="w-full min-h-12 px-gutter-md rounded-full bg-primary text-on-primary font-label text-label-lg hover:bg-primary-deep transition-colors"
                          >
                            {t('crops.journey.addEventBtn')}
                          </button>
                        </form>
                      </div>

                      {/* Timeline Events List */}
                      <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
                        <h3 className="font-headline text-headline-md text-on-surface">
                          {t('crops.journey.timelineTitle')}
                        </h3>
                        <div className="flex flex-col gap-gutter-sm">
                          {activeJourney.timeline.map((ev) => (
                            <div
                              key={ev.id}
                              className="rounded-md border border-outline-soft border-l-4 border-l-primary bg-surface p-gutter-sm"
                            >
                              <span className="inline-block rounded-full bg-mint-container px-2.5 py-0.5 font-label text-label-sm text-primary font-mono-num">
                                {t(`crops.journey.events.${ev.event_type}`, {
                                  defaultValue: ev.event_type,
                                })}{' '}
                                • {ev.event_date}
                              </span>
                              <p className="mt-1 font-title text-title-md text-on-surface">
                                {ev.title}
                              </p>
                              {ev.details && (
                                <p className="font-body text-body-md text-on-surface-muted">
                                  {ev.details}
                                </p>
                              )}
                            </div>
                          ))}
                        </div>
                      </section>
                    </div>
                  )}
                </div>
              )}
            </>
          )}

          {confirmDeleteId !== null && (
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
                    onClick={() => setConfirmDeleteId(null)}
                    className="min-h-12 flex-1 rounded-full border border-outline-soft bg-surface font-label text-label-lg text-on-surface"
                  >
                    {t('app.cancel')}
                  </button>
                  <button
                    type="button"
                    onClick={handleConfirmDelete}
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

      {/* ================================================================
          SUBTAB 2: CROP RECOMMENDATIONS (crop_recommendations/code.html)
      ================================================================ */}
      {subTab === 'advisor' && (
        <div className="flex flex-col gap-gutter-md">
          {!advice && <MeadowTitle scene="crops" title={t('crops.advisor.title')} subtitle={t('crops.advisor.subtitle')} />}

          {advice && (
            <div ref={resultRef} tabIndex={-1} aria-live="polite" className="km-result flex flex-col gap-gutter-md">
              {advice.check_readings ? (
                <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm flex flex-col gap-gutter-md">
                  <h3 className="font-headline text-headline-lg">{t('account.closest')}</h3>
                  <ol className="flex flex-col gap-gutter-sm">
                    {(advice.nearest_crops ?? advice.ml_result.top_predictions.map(p => p.crop)).map((crop, i) => (
                      <li key={crop} className="crop-line">
                        <CropPhoto crop={crop} />
                        <strong className="row-span-2">#{i+1} · {t('crops.names.'+crop, {defaultValue:crop})}</strong>
                      </li>
                    ))}
                  </ol>
                  <p className="bg-yellow-container text-on-yellow-container rounded-xl p-gutter-md">
                    {t('account.approximate')}
                  </p>
                  <button type="button" className="edit-readings" onClick={() => {
                    setAdvice(null)
                    requestAnimationFrame(() => document.querySelector<HTMLInputElement>('#advisor-fields input')?.focus())
                  }}>{t('account.edit')} →</button>
                </section>
              ) : <>
              {/* Stitch Primary Result Banner */}
              <section className="crop-winner bg-mint-container text-on-mint-container rounded-2xl p-gutter-lg shadow-sm flex flex-col gap-gutter-sm">
                <CropPhoto crop={advice.ml_result.predicted_crop} />
                <div className="winner-copy">
                <div>
                  <span className="px-gutter-sm py-1 rounded-full bg-surface-card text-primary font-label text-label-sm">
                    {t('crops.advisor.topMatch')}
                  </span>
                </div>
                <h3 className="font-headline text-headline-lg text-on-mint-container">
                  {t(`crops.names.${advice.ml_result.predicted_crop}`, {
                    defaultValue: advice.top_crop_info.display_name,
                  })}{' '}
                </h3>
                {advice.district_years !== undefined && <p>{advice.district_years ?
                  t('account.localCrop',{years:advice.district_years}) : t('account.noLocal')}</p>}
                <p className="font-body text-body-md text-on-surface-muted">
                  {advice.top_crop_info.description}
                </p>
                <button type="button" className="edit-readings" onClick={() => {
                  setAdvice(null)
                  requestAnimationFrame(() => document.querySelector<HTMLInputElement>('#advisor-fields input')?.focus())
                }}>{t('account.edit')} →</button>
                </div>
              </section>

              {advisorError && <p role="alert">{advisorError}</p>}
              {advice.ml_result.warnings.length > 0 && (
                <div className="bg-yellow-container text-on-yellow-container rounded-lg p-gutter-md flex flex-col gap-gutter-xs">
                  {advice.ml_result.warnings.map((_, idx) => (
                    <div key={idx} className="flex items-start gap-2 font-body text-body-md">
                      <span className="material-symbols-outlined shrink-0 mt-0.5" aria-hidden="true">
                        warning
                      </span>
                      <span>{t('account.weak')}</span>
                    </div>
                  ))}
                </div>
              )}

              <aside className="bg-sky-container text-on-sky-container rounded-lg p-gutter-md font-body text-body-md">
                {t('crops.advisor.scopeNote')}
              </aside>

              {/* Top 3 probabilities */}
              <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
                <h3 className="font-headline text-headline-md text-on-surface">
                  {t('crops.advisor.topThreeTitle')}
                </h3>
                <div className="flex flex-col gap-gutter-sm">
                  {matches.map((pred, idx) => {
                    if (pred.probability == null) return (
                      <div key={pred.crop} className="crop-line">
                        <CropPhoto crop={pred.crop} />
                        <span>#{idx+1} {t('crops.names.'+pred.crop, {defaultValue:pred.crop})}</span>
                        <small>{t('account.similar')}</small>
                      </div>
                    )
                    const pct = pred.probability * 100
                    return (
                      <div key={pred.crop} className="crop-line"><CropPhoto crop={pred.crop} />
                        <div className="flex justify-between font-body text-body-md font-mono-num mb-1">
                          <span>
                            #{idx + 1}{' '}
                            {t(`crops.names.${pred.crop}`, { defaultValue: pred.crop })}
                          </span>
                          <span>{pct.toFixed(1)}%</span>
                        </div>
                        <div className="w-full h-2.5 rounded-full bg-mint-container overflow-hidden">
                          <div
                            className="km-score h-full bg-primary rounded-full"
                            style={{ animationDelay: `${idx * 80}ms`, width: `${Math.min(100, Math.max(4, pct))}%` }}
                          />
                        </div>
                      </div>
                    )
                  })}
                </div>
              </section>

              {/* Personalized Context Cards */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
                <div className="bg-mint-container text-on-mint-container rounded-xl p-gutter-lg shadow-sm flex flex-col gap-gutter-sm">
                  <h3 className="font-headline text-headline-md flex items-center gap-gutter-xs">
                    <span className="material-symbols-outlined text-primary" aria-hidden="true">
                      check_circle
                    </span>
                    <span>{t('crops.advisor.whyTitle')}</span>
                  </h3>
                  <ul className="flex flex-col gap-1 font-body text-body-md">
                    {[t('account.common'), ...advice.supporting_conditions].map((item, i) => (
                      <li key={i}>• {item}</li>
                    ))}
                  </ul>
                </div>

                <div className="bg-lavender-container text-on-lavender-container rounded-xl p-gutter-lg shadow-sm flex flex-col gap-gutter-sm">
                  <h3 className="font-headline text-headline-md flex items-center gap-gutter-xs">
                    <span className="material-symbols-outlined text-warning" aria-hidden="true">
                      warning
                    </span>
                    <span>{t('crops.advisor.riskTitle')}</span>
                  </h3>
                  <ul className="flex flex-col gap-1 font-body text-body-md">
                    {advice.unsuitable_or_risks.length > 0 ? (
                      advice.unsuitable_or_risks.map((item, i) => <li key={i}>• {item}</li>)
                    ) : (
                      <li>• {t('crops.advisor.emptyRisks')}</li>
                    )}
                  </ul>
                </div>

                <div className="bg-surface-card rounded-xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
                  <h3 className="font-headline text-headline-md text-on-surface">
                    {t('crops.advisor.missingTitle')}
                  </h3>
                  <ul className="flex flex-col gap-1 font-body text-body-md text-on-surface-muted">
                    {advice.missing_information.length > 0 ? (
                      advice.missing_information.map((item, i) => <li key={i}>• {item}</li>)
                    ) : (
                      <li>• {t('crops.advisor.emptyMissing')}</li>
                    )}
                  </ul>
                </div>

                <div className="bg-yellow-container text-on-yellow-container rounded-xl p-gutter-lg shadow-sm flex flex-col gap-gutter-sm">
                  <h3 className="font-headline text-headline-md">
                    {t('crops.advisor.verifyTitle')}
                  </h3>
                  <ul className="flex flex-col gap-1 font-body text-body-md">
                    {advice.verify_before_sowing.map((item, i) => (
                      <li key={i}>• {item}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* PDF & CSV Downloads */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-gutter-sm">
                <button
                  type="button"
                  onClick={() =>
                    api.downloadReport('pdf', {
                      entered_params: advice.ml_result.cleaned_features,
                      top_predictions: advice.ml_result.top_predictions,
                      warnings: advice.ml_result.warnings,
                      generated_at: advice.ml_result.generated_at,
                      lang: currentLang,
                    }).catch((err) => setAdvisorError(err.message))
                  }
                  className="inline-flex items-center justify-center gap-gutter-sm min-h-12 px-gutter-md rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep transition-colors"
                >
                  <span className="material-symbols-outlined text-title-md" aria-hidden="true">
                    download
                  </span>
                  <span>{t('crops.advisor.downloadPdf')}</span>
                </button>
                <button
                  type="button"
                  onClick={() =>
                    api.downloadReport('csv', {
                      entered_params: advice.ml_result.cleaned_features,
                      top_predictions: advice.ml_result.top_predictions,
                      warnings: advice.ml_result.warnings,
                      generated_at: advice.ml_result.generated_at,
                      lang: currentLang,
                    }).catch((err) => setAdvisorError(err.message))
                  }
                  className="inline-flex items-center justify-center gap-gutter-sm min-h-12 px-gutter-md rounded-full bg-surface-card text-primary border border-outline-soft font-label text-label-lg shadow-sm hover:bg-mint-container transition-colors"
                >
                  <span className="material-symbols-outlined text-title-md" aria-hidden="true">
                    download
                  </span>
                  <span>{t('crops.advisor.downloadCsv')}</span>
                </button>
              </div>
              </>}
            </div>
          )}
          {!advice && <>
          {/* Stitch 3:1 Action Bar */}
          <div className="advisor-tools grid grid-cols-1 sm:grid-cols-4 gap-gutter-sm">
            <button
              type="button"
              disabled={predicting} onClick={handleLoadExample}
              className="sm:col-span-3 min-h-12 px-gutter-md rounded-full bg-surface-card text-primary border border-outline-soft font-label text-label-lg shadow-sm hover:bg-mint-container transition-colors duration-150"
            >
              <span className="material-symbols-outlined" aria-hidden="true">science</span>
              {t('crops.advisor.loadExample')}
            </button>
            <button
              type="button"
              disabled={predicting} onClick={handleResetAdvisor}
              className="sm:col-span-1 min-h-12 px-gutter-md rounded-full bg-surface-card text-on-surface border border-outline-soft font-label text-label-lg shadow-sm hover:bg-yellow-container transition-colors duration-150 inline-flex items-center justify-center gap-1.5"
            >
              <span className="material-symbols-outlined text-title-md" aria-hidden="true">
                refresh
              </span>
              <span>{t('crops.advisor.reset')}</span>
            </button>
          </div>

          {loadedNote && (
            <div className="bg-sky-container text-on-sky-container rounded-md p-gutter-sm font-label text-label-md">
              {loadedNote}
            </div>
          )}

          {/* 7 Soil & Weather Inputs */}
          <form
            id="advisor-fields" onSubmit={handlePredict}
            className="bg-surface-card text-on-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md"
          >
            {!loadedNote && <p className="text-sm text-primary">{t('account.soil')}</p>}
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-gutter-md">
              {FEATURES.map((feat) => (
                <label
                  key={feat}
                  className={`flex flex-col gap-1 ${feat === 'rainfall' ? 'sm:col-span-2' : ''}`}
                >
                  <span className="font-label text-label-md text-on-surface">
                    <span className="reading-mark" aria-hidden="true">{['N','P','K'].includes(feat)?feat:
                      <span className="material-symbols-outlined">{{temperature:'thermostat',humidity:'humidity_percentage',ph:'science',rainfall:'rainy',N:'',P:'',K:''}[feat]}</span>}</span>
                    {t(`crops.advisor.features.${feat}`)}
                  </span>
                  <input
                    type="text"
                    inputMode="decimal"
                    value={advisorInputs[feat]}
                    disabled={predicting}
                    onChange={(e) => {
                      const value = e.currentTarget.value.replace(/[০-৯०-९]/g, c => String(c.charCodeAt(0) - (c >= '০' ? 2534 : 2406)))
                      soilFields.current.add(feat)
                      setAdvice(null)
                      setLoadedNote(null)
                      setAdvisorInputs({ ...advisorInputs, [feat]: value })
                    }}
                    className={MONO_INPUT_CLS}
                  />
                  <span className="font-body text-label-sm text-on-surface-muted">
                    {t(`crops.advisor.features.${feat}Unit`)}
                    <small className="block text-xs mt-1 text-slate-500">{t('account.range',{low:bounds[feat][0],high:bounds[feat][1]})}</small>
                  </span>
                </label>
              ))}
            </div>

            {advisorError && (
              <p className="font-label text-label-md text-error">{advisorError}</p>
            )}

            <button
              type="submit"
              disabled={predicting}
              className="w-full min-h-14 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep transition-colors duration-150 disabled:opacity-60"
            >
              {predicting ? '...' : t('crops.advisor.predictBtn')}
            </button>
          </form>

          </>}
        </div>
      )}

      {/* ================================================================
          SUBTAB 3: LEAF & PEST CHECK (leaf_diagnosis/code.html)
      ================================================================ */}
      {subTab === 'leaf' && (
        <div className="leaf-workspace flex flex-col gap-gutter-md">


          {!leafResult && <form ref={leafPanel} tabIndex={-1} aria-busy={checking}
            onSubmit={async (e) => {
              e.preventDefault()
              setLeafError(null)
              setLeafSavedMsg(null)
              if (checking) return
              if (!leafSymptoms.trim() && !leafPhotoName) {
                setLeafError(t('crops.leaf.needInput'))
                return
              }
              try {
                setChecking(true)
                setLeafResult(null)
                const image = leafPhotoPreview?.split(',')[1]
                const local = await api.checkLeafObservation({
                  image, crop_name:leafCrop, symptoms:leafSymptoms, has_image:Boolean(image), lang:currentLang,
                })
                const finalResult=await reviewPhoto(local,image)
                focusLeafPanel.current=true
                setLeafResult(finalResult)
              } catch {
                setLeafError(t('app.loadError'))
              } finally {setChecking(false)}
            }}
            className="leaf-form bg-surface-card text-on-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md"
          >
            {/* Large Photo Upload / Camera Box */}
            <div className="flex flex-col gap-gutter-xs">
              <label className="camera-tile border-2 border-dashed border-outline rounded-xl p-gutter-lg bg-surface flex flex-col items-center justify-center gap-gutter-sm text-center cursor-pointer hover:border-primary transition-colors duration-150">
                <div className="w-14 h-14 rounded-full bg-mint-container text-primary flex items-center justify-center">
                  <span className="material-symbols-outlined text-headline-lg" aria-hidden="true">
                    add_a_photo
                  </span>
                </div>
                <span className="font-title text-title-md text-on-surface">
                  {t('crops.leaf.photoLabel')}
                </span>
                <span className="font-body text-body-md text-on-surface-muted">
                  {t('crops.leaf.photoHint')}
                </span>
                <input
                  type="file"
                  accept="image/*"
                  capture="environment"
                  className="sr-only"
                  disabled={checking} onChange={choosePhoto}
                />
              </label>
              <label className="leaf-gallery">
                <span className="material-symbols-outlined" aria-hidden="true">photo_library</span>
                {t('crops.leaf.gallery')}
                <input type="file" accept="image/*" className="sr-only" disabled={checking} onChange={choosePhoto}/>
              </label>
            </div>

            {leafPhotoName && (
              <div className="bg-mint-container rounded-xl p-gutter-md flex flex-col gap-gutter-sm">
                <p className="font-label text-label-md text-on-mint-container">
                  {t('crops.leaf.photoSelected', { name: leafPhotoName })}
                </p>
                {leafPhotoPreview && (
                  <img
                    src={leafPhotoPreview}
                    alt={leafPhotoName}
                    className="max-h-48 w-full rounded-md object-contain bg-surface-card"
                  />
                )}
              </div>
            )}

            <label className="flex flex-col gap-gutter-xs">
              <span className="font-label text-label-md text-on-surface">
                {t('crops.leaf.cropNameLabel')}
              </span>
              <input
                type="text"
                value={leafCrop}
                disabled={checking} onChange={(e) => {setLeafResult(null);setLeafCrop(e.target.value)}}
                placeholder={t('crops.leaf.cropNamePlaceholder')}
                className={INPUT_CLS}
              />
            </label>

            <div className="flex flex-col gap-gutter-xs">
              <div className="flex flex-wrap items-center justify-between gap-gutter-sm">
                <span className="font-label text-label-md text-on-surface">
                  {t('crops.leaf.symptomsLabel')}
                </span>
                {leafVoice.speechRecognitionSupported && (
                  <button
                    type="button"
                    onClick={
                      leafVoice.isListening ? leafVoice.stopListening : () => leafVoice.startListening()
                    }
                    className={`inline-flex items-center gap-1.5 min-h-10 px-gutter-md rounded-full font-label text-label-md text-on-primary transition-colors duration-150 ${
                      leafVoice.isListening ? 'bg-error' : 'leaf-mic'
                    }`}
                  >
                    <span className="material-symbols-outlined text-label-lg" aria-hidden="true">
                      {leafVoice.isListening ? 'mic_off' : 'mic'}
                    </span>
                    <span>
                      {leafVoice.isListening ? t('crops.leaf.listeningBtn') : t('crops.leaf.voiceBtn')}
                    </span>
                  </button>
                )}
              </div>
              {leafVoice.voiceError && <p role="alert" className="text-error">{t('ask.micError')}</p>}
              <textarea
                rows={3}
                value={leafSymptoms}
                disabled={checking} onChange={(e) => {setLeafResult(null);setLeafSymptoms(e.target.value)}}
                placeholder={t('crops.leaf.symptomsPlaceholder')}
                className="w-full p-gutter-md rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-body text-body-lg"
              />
            </div>

            {leafPhotoPreview && <label className="leaf-privacy">
              <input type="checkbox" checked={autoReview} disabled={checking} onChange={e=>setAutoReview(e.target.checked)}/>
              <span>{t('review.privacy')}</span>
            </label>}
            {leafError && <p role="alert" className="font-label text-label-md text-error">{leafError}</p>}

            <button type="submit" disabled={checking} className="leaf-submit">
              <span className="material-symbols-outlined" aria-hidden="true">document_scanner</span>
              {checking ? t('crops.leaf.working') : t('crops.leaf.submitBtn')} →
            </button>
          </form>}

          {leafResult && (
            <section ref={leafPanel} tabIndex={-1} aria-live="polite" aria-label={t('crops.leaf.resultTitle')}
              className="km-result leaf-outcome rounded-2xl p-gutter-lg shadow-sm flex flex-col gap-gutter-md">
              <div className="leaf-heading">
                {leafPhotoPreview && <img src={leafPhotoPreview} alt={t('crops.leaf.photoLabel')}/>}
                <div>
                  <h3>{t('crops.leaf.resultTitle')}</h3>
                  <button type="button" className="edit-readings" disabled={checking} onClick={()=>{
                    setLeafResult(null)
                    setLeafError(null)
                    setLeafSavedMsg(null)
                    focusLeafPanel.current=true
                  }}>{t('review.edit')} →</button>
                </div>
              </div>
              <p className="leaf-finding" lang={leafResult.lang}>{leafResult.summary}</p>
              <h4 className="font-bold">{t('review.next')}</h4>
              <ol className="leaf-actions" lang={leafResult.lang}>
                {leafResult.next_steps.map((step,i)=><li key={i}>{step.replace(/^[•\s]*[0-9০-৯०-९]+[.)]\s*/, '')}</li>)}
              </ol>
              <div className="bg-yellow-container text-on-yellow-container rounded-md p-gutter-sm font-body text-body-md">
                {leafResult.safety_notice}
              </div>
              {leafError && <p role="alert" className="text-error">{leafError}</p>}
              {!farmProfile && <button className="account-primary" onClick={onGoToFarm}>{t('farm.title')}</button>}
              {farmProfile && (
                <div className="pt-gutter-xs">
                  {journeys.length>0 && <select className="w-full p-3 mb-2" aria-label={t('crops.tabs.journey')}
                    value={activeJourney?.id} onChange={e=>{setSelectedJourneyId(Number(e.target.value));setLeafSavedMsg(null)}}>
                    {journeys.map(j=><option value={j.id} key={j.id}>{j.crop_name} · {j.sowing_date}</option>)}
                  </select>}
                  <button
                    type="button" disabled={checking || !!leafSavedMsg}
                    onClick={async () => {
                      if(!activeJourney){onSubTabChange('journey');return}
                      setChecking(true)
                      try {
                        await api.addTimelineEvent(activeJourney.id, {
                          event_date:new Date().toISOString().slice(0,10),event_type:'Problem Noticed',
                          title:leafCrop.trim() || t('crops.leaf.title'),
                          details:[leafResult.summary,leafSymptoms.trim(),leafResult.safety_notice,...leafResult.next_steps].filter(Boolean).join(' · '),language:currentLang,
                        })
                        setLeafSavedMsg(t('crops.leaf.savedToJourneyMsg'))
                        onJourneyChanged()
                      } catch {setLeafError(t('app.loadError'))}
                      finally {setChecking(false)}
                    }}
                    className="w-full min-h-12 px-gutter-md rounded-full bg-surface-card text-primary font-label text-label-lg shadow-sm hover:bg-surface transition-colors"
                  >
                    {t(activeJourney?'crops.leaf.saveToJourneyBtn':'crops.tabs.journey')}
                  </button>
                  {leafSavedMsg && (
                    <p className="mt-2 font-label text-label-md text-primary">{leafSavedMsg}</p>
                  )}
                </div>
              )}
            </section>
          )}

          {!leafResult && <aside className="bg-yellow-container text-on-yellow-container rounded-lg p-gutter-md font-body text-body-md flex items-start gap-gutter-sm">
            <span className="material-symbols-outlined shrink-0 mt-0.5" aria-hidden="true">
              info
            </span>
            <p>{t('crops.leaf.disclaimer')}</p>
          </aside>}
        </div>
      )}

      {/* ================================================================
          SUBTAB 4: CROP GUIDE (crop_guide/code.html)
      ================================================================ */}
      {subTab === 'library' && libraryError && <p role="alert">{t('app.loadError')}</p>}
      {subTab === 'library' && (
        <div className="flex flex-col gap-gutter-md">
          <MeadowTitle scene="guide" title={t('crops.library.title')} subtitle={t('home.quickLibrarySub')} />

          <label className="relative flex items-center">
            <span
              className="material-symbols-outlined text-on-surface-muted absolute left-4 pointer-events-none"
              aria-hidden="true"
            >
              search
            </span>
            <input
              type="search"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder={t('crops.library.searchPlaceholder')}
              className="w-full min-h-12 pl-12 pr-gutter-md py-gutter-sm rounded-full bg-surface-card text-on-surface border border-outline-soft shadow-sm focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-body text-body-lg"
            />
          </label>

          <section className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md items-stretch">
            {filteredLibrary.map((crop) => (
              <article
                key={crop.label}
                className="library-entry bg-surface-card rounded-xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col justify-between gap-gutter-sm h-full"
              >
                <CropPhoto crop={crop.label}/>
                <div className="flex flex-col gap-gutter-xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="px-gutter-sm py-0.5 rounded-full bg-mint-container text-on-mint-container font-label text-label-sm">
                      {crop.category}
                    </span>
                    <span className="font-label text-label-sm text-on-surface-muted">
                      {t('crops.library.samplesCount', { count: crop.sample_count || 100 })}
                    </span>
                  </div>
                  <h3 className="font-headline text-headline-md text-on-surface">
                    {t(`crops.names.${crop.label}`, { defaultValue: crop.display_name })}{' '}
                    <span className="font-body text-body-md text-on-surface-muted italic">
                      {crop.scientific_name}
                    </span>
                  </h3>
                  <p className="font-body text-body-md text-on-surface-muted">{crop.description}</p>
                </div>

                <div className="flex flex-col gap-gutter-sm">
                  {crop.dataset_medians && (
                    <div className="bg-surface rounded-md p-gutter-sm flex flex-wrap gap-x-3 gap-y-1 font-mono-num text-label-sm text-on-surface">
                      <span>N {crop.dataset_medians.N}</span>
                      <span>P {crop.dataset_medians.P}</span>
                      <span>K {crop.dataset_medians.K}</span>
                      <span>{crop.dataset_medians.temperature}°C</span>
                      <span>{crop.dataset_medians.humidity}%</span>
                      <span>pH {crop.dataset_medians.ph}</span>
                      <span>{crop.dataset_medians.rainfall} mm</span>
                    </div>
                  )}
                  {crop.reference_url && (
                    <a
                      href={crop.reference_url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 font-label text-label-md text-primary hover:underline"
                    >
                      <span>{t('crops.library.referenceLink')}</span>
                      <span className="material-symbols-outlined text-label-md" aria-hidden="true">
                        open_in_new
                      </span>
                    </a>
                  )}
                </div>
              </article>
            ))}
          </section>
        </div>
      )}
    </div>
  )
}
