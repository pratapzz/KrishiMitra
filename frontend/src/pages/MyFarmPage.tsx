import { MeadowTitle } from '../components/MeadowTitle'
import { IndiaLocation } from '../components/IndiaLocation'
import React, { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../api/client'
import type { SupportedLang } from '../i18n'
import type { FarmProfile } from '../types/krishimitra'

interface MyFarmPageProps {
  setup?: boolean
  profile: FarmProfile | null
  defaultUserName?: string
  currentLang: SupportedLang
  onLanguageChange: (lang: SupportedLang) => void
  onSaved: (profile: FarmProfile) => void
}

const LAND_UNITS: Array<'bigha' | 'katha' | 'acre'> = ['bigha', 'katha', 'acre']
const SOIL_TYPES = [
  'Unknown / Not Tested',
  'Alluvial',
  'Clay / Heavy Loam',
  'Sandy / Loamy Sand',
  'Loamy',
  'Red / Laterite',
  'Black (Regur)',
]
const IRRIGATION_MODES = [
  'Unknown',
  'Rainfed Only',
  'Limited / Seasonal',
  'Canal / Pond Available',
  'Borewell / Pump Available',
  'Drip / Sprinkler Available',
]
const SEASONS = [
  'Kharif (Monsoon)',
  'Rabi (Winter)',
  'Zaid (Summer)',
  'Perennial / Year-round',
  'Not Sure',
]

const INPUT_CLS =
  'w-full min-h-12 px-gutter-md py-gutter-sm rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-body text-body-lg'

const MONO_INPUT_CLS =
  'w-full min-h-12 px-gutter-md py-gutter-sm rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-mono-num text-mono-md'

export const MyFarmPage: React.FC<MyFarmPageProps> = ({
  profile,
  defaultUserName = '',
  currentLang,
  onLanguageChange,
  setup,
  onSaved,
}) => {
  const { t } = useTranslation()

  const [farmerName, setFarmerName] = useState(defaultUserName)
  const [village, setVillage] = useState('')
  const [district, setDistrict] = useState('')
  const [stateName, setStateName] = useState('')
  const [preferredLanguage, setPreferredLanguage] = useState<SupportedLang>(currentLang)
  const [landArea, setLandArea] = useState('0')
  const [landUnit, setLandUnit] = useState<'bigha' | 'katha' | 'acre'>('bigha')
  const [soilType, setSoilType] = useState('Unknown / Not Tested')
  const [irrigation, setIrrigation] = useState('Unknown')
  const [budgetInr, setBudgetInr] = useState('0')
  const [previousCrop, setPreviousCrop] = useState('')
  const [season, setSeason] = useState('Kharif (Monsoon)')

  const [saving, setSaving] = useState(false)
  const [statusMsg, setStatusMsg] = useState<string | null>(null)
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  // Reset the draft only when its source changes, retaining save feedback.
  const [source, setSource] = useState({ profile: null as FarmProfile | null, currentLang, defaultUserName })
  if (profile !== source.profile || currentLang !== source.currentLang || defaultUserName !== source.defaultUserName) {
    setSource({ profile, currentLang, defaultUserName })
    if (profile) {
      setFarmerName(profile.farmer_name || '')
      setVillage(profile.village || '')
      setDistrict(profile.district || '')
      setStateName(profile.state || '')
      setPreferredLanguage(currentLang)
      setLandArea(String(profile.land_area ?? 0))
      setLandUnit(profile.land_unit || 'bigha')
      setSoilType(profile.soil_type || 'Unknown / Not Tested')
      setIrrigation(profile.irrigation_availability || 'Unknown')
      setBudgetInr(String(profile.budget_inr ?? 0))
      setPreviousCrop(profile.previous_crop || '')
      setSeason(profile.current_season || 'Kharif (Monsoon)')
    } else {
      setFarmerName((prev) => prev || defaultUserName)
      setPreferredLanguage(currentLang)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setStatusMsg(null)
    setErrorMsg(null)

    const parsedArea = Number(landArea)
    const parsedBudget = Number(budgetInr)
    if (
      Number.isNaN(parsedArea) ||
      parsedArea < 0 ||
      Number.isNaN(parsedBudget) ||
      parsedBudget < 0
    ) {
      setErrorMsg(t('farm.invalidNumber'))
      return
    }

    setSaving(true)
    try {
      const res = await api.saveFarm({
        farmer_name: farmerName.trim(),
        village: village.trim(),
        district: district.trim(),
        state: stateName.trim(),
        preferred_language: preferredLanguage,
        land_area: parsedArea,
        land_unit: landUnit,
        soil_type: soilType,
        irrigation_availability: irrigation,
        budget_inr: parsedBudget,
        previous_crop: previousCrop.trim(),
        current_season: season,
      })
      onLanguageChange(res.profile.preferred_language)
      onSaved(res.profile)
      setStatusMsg(t('farm.savedSuccess'))
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : t('app.loadError'))
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="flex flex-col gap-gutter-lg">
      {/* Stitch Page Header Banner (my_farm/code.html) */}
      <MeadowTitle scene="farm" title={t('farm.title')} subtitle={t('farm.subtitle')} />

      {/* Stitch Farm Profile Form Card */}
      <form
        onSubmit={handleSubmit}
        className="bg-surface-card text-on-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-md"
      >
        <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
          <label className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{t('farm.nameLabel')}</span>
            <input
              type="text"
              value={farmerName}
              onChange={(e) => setFarmerName(e.target.value)}
              placeholder={t('farm.namePlaceholder')}
              className={INPUT_CLS}
            />
          </label>

          <label className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{t('farm.languageLabel')}</span>
            <select
              value={preferredLanguage}
              onChange={(e) => setPreferredLanguage(e.target.value as SupportedLang)}
              className={INPUT_CLS}
            >
              <option value="bn">বাংলা</option>
              <option value="hi">हिन्दी</option>
              <option value="en">English</option>
            </select>
          </label>

          <IndiaLocation state={stateName} district={district} village={village} className={INPUT_CLS}
            onChange={(s,d,v)=>{setStateName(s);setDistrict(d);setVillage(v)}} />

          <div className="grid grid-cols-2 gap-gutter-sm">
            <label className="flex flex-col gap-gutter-xs">
              <span className="font-label text-label-md text-on-surface">{t('farm.landAreaLabel')}</span>
              <input
                type="number"
                min="0"
                step="0.1"
                value={landArea}
                onChange={(e) => setLandArea(e.target.value)}
                className={MONO_INPUT_CLS}
              />
            </label>
            <label className="flex flex-col gap-gutter-xs">
              <span className="font-label text-label-md text-on-surface">{t('farm.landUnitLabel')}</span>
              <select
                value={landUnit}
                onChange={(e) => setLandUnit(e.target.value as 'bigha' | 'katha' | 'acre')}
                className={INPUT_CLS}
              >
                {LAND_UNITS.map((u) => (
                  <option key={u} value={u}>
                    {t(`farm.units.${u}`)}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <label className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{t('farm.soilTypeLabel')}</span>
            <select
              value={soilType}
              onChange={(e) => setSoilType(e.target.value)}
              className={INPUT_CLS}
            >
              {SOIL_TYPES.map((s) => (
                <option key={s} value={s}>
                  {t(`farm.soilTypes.${s}`)}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{t('farm.irrigationLabel')}</span>
            <select
              value={irrigation}
              onChange={(e) => setIrrigation(e.target.value)}
              className={INPUT_CLS}
            >
              {IRRIGATION_MODES.map((m) => (
                <option key={m} value={m}>
                  {t(`farm.irrigationModes.${m}`)}
                </option>
              ))}
            </select>
          </label>

          <label className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{t('farm.budgetLabel')}</span>
            <input
              type="number"
              min="0"
              step="100"
              value={budgetInr}
              onChange={(e) => setBudgetInr(e.target.value)}
              className={MONO_INPUT_CLS}
            />
          </label>

          <label className="flex flex-col gap-gutter-xs">
            <span className="font-label text-label-md text-on-surface">{t('farm.previousCropLabel')}</span>
            <input
              type="text"
              value={previousCrop}
              onChange={(e) => setPreviousCrop(e.target.value)}
              placeholder={t('farm.previousCropPlaceholder')}
              className={INPUT_CLS}
            />
          </label>

          <label className="flex flex-col gap-gutter-xs md:col-span-2">
            <span className="font-label text-label-md text-on-surface">{t('farm.seasonLabel')}</span>
            <select
              value={season}
              onChange={(e) => setSeason(e.target.value)}
              className={INPUT_CLS}
            >
              {SEASONS.map((s) => (
                <option key={s} value={s}>
                  {t(`farm.seasons.${s}`)}
                </option>
              ))}
            </select>
          </label>
        </div>

        {errorMsg && (
          <div className="bg-error/10 text-error rounded-md p-gutter-sm flex items-center gap-gutter-sm font-body text-body-md">
            <span className="material-symbols-outlined shrink-0" aria-hidden="true">
              error
            </span>
            <span>{errorMsg}</span>
          </div>
        )}

        {statusMsg && (
          <div className="bg-mint-container text-on-mint-container rounded-md p-gutter-sm flex items-center gap-gutter-sm font-body text-body-md">
            <span className="material-symbols-outlined text-primary shrink-0" aria-hidden="true">
              check_circle
            </span>
            <span>{statusMsg}</span>
          </div>
        )}

        <button
          type="submit"
          disabled={saving}
          className="w-full min-h-14 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep transition-colors duration-150 disabled:opacity-60"
        >
          {saving ? '...' : t(setup ? 'account.save' : 'farm.saveBtn')}
        </button>
      </form>
    </div>
  )
}
