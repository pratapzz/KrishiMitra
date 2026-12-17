import { MeadowTitle } from '../components/MeadowTitle'
import React, { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../api/client'
import { useVoiceAssistant } from '../hooks/useVoiceAssistant'
import type { SupportedLang } from '../i18n'
import type {
  AssistantResponse, ManualWeatherProfile,
  CropsSubTab,
  MoreSection,
  NavTab,
  QuickQuestion,
} from '../types/krishimitra'

interface AskMitraPageProps {
  weather: ManualWeatherProfile | null
  soil: Record<string, number> | null
  medians: Record<string, number>
  currentLang: SupportedLang
  autoListenOnOpen: boolean
  onConsumedAutoListen: () => void
  onVoiceNavigate: (
    tab: NavTab,
    cropsSub?: CropsSubTab,
    moreSec?: MoreSection,
    cropFilter?: string,
  ) => void
}

export const AskMitraPage: React.FC<AskMitraPageProps> = ({
  currentLang,
  weather,soil,
  autoListenOnOpen,
  onConsumedAutoListen,
  onVoiceNavigate,
}) => {
  const { t, i18n } = useTranslation()
  const voice = useVoiceAssistant(currentLang)

  const [quickQuestions, setQuickQuestions] = useState<QuickQuestion[]>([])
  const [aiConfigured, setAiConfigured] = useState(false)
  const [response, setResponse] = useState<AssistantResponse | null>(null)
  const [voiceActionBanner, setVoiceActionBanner] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const reply = React.useRef<HTMLElement>(null)
  useEffect(() => { if (response) reply.current?.scrollIntoView({block:'start'}) },[response])
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  useEffect(() => {
    api
      .getQuickQuestions(currentLang)
      .then((res) => {
        setQuickQuestions(res.questions)
        setAiConfigured(res.ai_provider_configured)
      })
      .catch(() => setErrorMsg(t('app.loadError')))
  }, [currentLang, t])

  useEffect(() => {
    if (autoListenOnOpen) {
      onConsumedAutoListen()
      if (voice.speechRecognitionSupported) {
        voice.startListening()
      }
    }
  }, [autoListenOnOpen, onConsumedAutoListen, voice])

  const submitQuery = async (textToSubmit: string) => {
    const clean = textToSubmit.trim()
    const language = /[অ-৿]/.test(clean) ? 'bn' : /[ऀ-ॿ]/.test(clean) ? 'hi' : /[a-z]/i.test(clean) ? 'en' : currentLang
    const replyText = i18n.getFixedT(language)
    setErrorMsg(null)
    setVoiceActionBanner(null)
    if (!clean) {
      setVoiceActionBanner(replyText('voice.emptyCommand'))
      return
    }

    setResponse(null)
    setLoading(true)
    try {
      const route = await api.routeVoice(clean, language)

      if (route.blocked_destructive) {
        const msg = replyText(route.spoken_reply_key)
        setVoiceActionBanner(msg)
        voice.speak(msg)
        return
      }

      const cropQuestion = /ফসল|চাষ|ফশল|শস্য|ফসলটা|फसल|खेती|crop|grow|plant/i.test(clean)
        && /আবহাও|এখন|ওয়েদার|ওয়েদার|কোন|ভালো|ভাল|বেটার|উপযুক্ত|কী চাষ|কি চাষ|मौसम|कौन|weather|best|which|suit|what/i.test(clean)
      if (cropQuestion && !/পাতা|पत्त|leaves|leaf|রোগ|disease|कीट/i.test(clean)) {
        const guard = await api.askAssistant(clean,language)
        if (guard.is_high_risk) {
          setResponse(guard)
          voice.speak(guard.answer)
          return
        }
        let answer = replyText('account.location')
        if (weather) {
          let tip = replyText('account.need')
          if (soil?.rainfall) {
            const result = await api.predictCrop({...soil,temperature:weather.temperature,humidity:weather.humidity,lang:language})
            const crops = replyText('crops.names.'+result.ml_result.predicted_crop)
            tip = result.check_readings ? replyText('account.weak') : replyText('account.match',{crops})
          }
          answer = [weather.temperature+'°C · '+weather.humidity+'% · '+weather.rainfall+' mm',tip].join('\n')
        }
        setResponse({...guard,answer,matched_topic:'weather_match',mode:replyText('crops.tabs.advisor'),fallback_mode:false})
        voice.speak(answer)
        return
      }
      const isCommand = exampleCommands.includes(clean) ||
        /^(open|go to|show me|take me|navigate|start)\b|খুল|খোল|खोल/i.test(clean)
      if (isCommand && route.intent !== 'ask_question' && route.intent !== 'empty' && route.target_tab) {
        const spokenMsg = replyText(route.spoken_reply_key)
        setVoiceActionBanner(spokenMsg)
        voice.speak(spokenMsg)
        onVoiceNavigate(
          route.target_tab,
          route.target_tab === 'crops' ? route.target_section as CropsSubTab : undefined,
          route.target_tab === 'more' ? route.target_section as MoreSection : undefined,
          route.crop_label || undefined,
        )
        return
      }

      const ans = await api.askAssistant(clean, language)
      if (weather && !ans.is_high_risk && /আবহাও|weather|मौसम|তাপমাত্রা|temperature/i.test(clean)) {
        ans.answer = weather.temperature+'°C · '+weather.humidity+'% · '+weather.rainfall+' mm'
      }
      setResponse(ans)
      voice.speak(ans.answer)
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : replyText('app.loadError'))
    } finally {
      setLoading(false)
    }
  }

  const exampleCommands = t('ask.voiceExamples', { returnObjects: true }) as string[]

  return (
    <div className="flex flex-col gap-gutter-md">
      {/* Stitch Header Banner (ai_assistant/code.html) */}
      <MeadowTitle scene="mitra" title={t('ask.title')} subtitle={t('ask.subtitle')}><small className="mitra-status">{aiConfigured ? t('ask.liveAiBadge') : t('ask.fallbackBadge')}</small></MeadowTitle>

      <button type="button" className="ask-weather" disabled={loading} onClick={() => {
        voice.setTranscript(t('account.ask'))
        submitQuery(t('account.ask'))
      }}><span aria-hidden="true" className="material-symbols-outlined">partly_cloudy_day</span>{t('account.ask')} →</button>
      {/* Stitch Voice & Chat Card */}
      <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col items-center gap-gutter-md">
        {voice.speechRecognitionSupported ? (
          <div className="flex flex-col items-center gap-gutter-sm py-gutter-sm">
            <button
              type="button"
              onClick={voice.isListening ? voice.stopListening : voice.startListening}
              aria-label={voice.isListening ? t('ask.micListening') : t('ask.micTap')}
              className={`w-20 h-20 rounded-full text-on-primary shadow-sm flex items-center justify-center focus-visible:outline-2 focus-visible:outline-offset-4 focus-visible:outline-primary transition-colors duration-150 ${
                voice.isListening ? 'bg-error animate-pulse' : 'bg-primary hover:bg-primary-deep'
              }`}
            >
              <span className="material-symbols-outlined text-display-lg" aria-hidden="true">
                {voice.isListening ? 'mic_off' : 'mic'}
              </span>
            </button>
            <span className="font-headline text-headline-md text-on-surface text-center">
              {voice.isListening ? t('ask.micListening') : t('ask.micTap')}
            </span>
          </div>
        ) : (
          <div className="w-full rounded-md bg-yellow-container text-on-yellow-container p-gutter-md font-body text-body-md">
            {t('ask.micUnsupported')}
          </div>
        )}

        {voice.voiceError && <p role="alert">{t('ask.micError')}</p>}
        {/* Editable Voice/Text Box with Photo & Listen chips */}
        <div className="w-full flex flex-col gap-gutter-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <label htmlFor="ask-input" className="font-label text-label-md text-on-surface">
              {t('ask.transcriptLabel')}
            </label>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => onVoiceNavigate('crops', 'leaf')}
                className="inline-flex items-center gap-1 px-gutter-sm py-1 rounded-full bg-sky-container text-on-sky-container font-label text-label-sm hover:opacity-90 transition-opacity"
              >
                <span className="material-symbols-outlined text-label-md" aria-hidden="true">
                  add_a_photo
                </span>
                <span>{t('ask.photoChip')}</span>
              </button>
              {voice.speechSynthesisSupported && (
                <button
                  type="button"
                  onClick={() => {
                    if (response) voice.speak(response.answer)
                    else if (voice.transcript.trim()) voice.speak(voice.transcript)
                  }}
                  className="inline-flex items-center gap-1 px-gutter-sm py-1 rounded-full bg-mint-container text-on-mint-container font-label text-label-sm hover:bg-outline-soft transition-colors"
                >
                  <span className="material-symbols-outlined text-label-md" aria-hidden="true">
                    volume_up
                  </span>
                  <span>{t('ask.speakBtn')}</span>
                </button>
              )}
            </div>
          </div>
          <textarea
            id="ask-input"
            rows={3}
            onKeyDown={e=>{if(e.key==='Enter' && !e.shiftKey && !e.nativeEvent.isComposing && !loading){e.preventDefault();void submitQuery(voice.transcript)}}}
            value={voice.transcript}
            onChange={(e) => voice.setTranscript(e.target.value)}
            placeholder={t('ask.transcriptPlaceholder')}
            className="w-full p-gutter-md rounded-md bg-surface-input text-on-surface-input border border-outline focus:border-primary focus:ring-2 focus:ring-primary/20 focus:outline-none font-body text-body-lg"
          />
        </div>

        <button
          type="button"
          disabled={loading}
          onClick={() => submitQuery(voice.transcript)}
          className="w-full min-h-14 px-gutter-lg py-gutter-sm rounded-full bg-primary text-on-primary font-label text-label-lg shadow-sm hover:bg-primary-deep inline-flex items-center justify-center gap-gutter-sm transition-colors duration-150 disabled:opacity-60"
        >
          <span className="material-symbols-outlined text-title-md" aria-hidden="true">
            send
          </span>
          <span>{loading ? '...' : t('ask.sendBtn')}</span>
        </button>
      </section>

      {voiceActionBanner && (
        <div className="bg-sky-container text-on-sky-container rounded-xl p-gutter-md font-title text-title-md shadow-sm">
          {t('ask.voiceActionLabel')}: {voiceActionBanner}
        </div>
      )}

      {errorMsg && (
        <div className="bg-error/10 text-error rounded-md p-gutter-md font-body text-body-md">
          {errorMsg}
        </div>
      )}

      {/* Stitch AI Reply Card */}
      {response && (
        <section
          ref={reply} className={`scroll-mt-24 rounded-2xl p-gutter-lg shadow-sm flex flex-col gap-gutter-sm ${
            response.is_high_risk
              ? 'bg-yellow-container text-on-yellow-container'
              : 'bg-mint-container text-on-mint-container'
          }`}
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-gutter-sm">
              <img
                src="/krishimitra-logo.png"
                alt={t('app.name')}
                className="w-8 h-8 rounded-full object-cover border border-outline-soft"
              />
              <span className="font-title text-title-md">{t('ask.replyTitle')}</span>
            </div>

            {voice.speechSynthesisSupported && (
              <div className="flex flex-wrap items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => voice.speak(response.answer)}
                  className="inline-flex items-center gap-1 px-gutter-sm py-1 rounded-full bg-surface-card text-primary font-label text-label-sm shadow-sm"
                >
                  <span className="material-symbols-outlined text-label-md" aria-hidden="true">
                    volume_up
                  </span>
                  <span>{t('ask.speakBtn')}</span>
                </button>
                <button
                  type="button"
                  onClick={voice.stopSpeaking}
                  className="inline-flex items-center gap-1 px-gutter-sm py-1 rounded-full bg-surface-card text-on-surface font-label text-label-sm shadow-sm"
                >
                  <span className="material-symbols-outlined text-label-md" aria-hidden="true">
                    stop
                  </span>
                  <span>{t('ask.stopBtn')}</span>
                </button>
                <button
                  type="button"
                  disabled={!voice.hasLastSpoken}
                  onClick={voice.replay}
                  className="inline-flex items-center gap-1 px-gutter-sm py-1 rounded-full bg-surface-card text-on-surface font-label text-label-sm shadow-sm disabled:opacity-50"
                >
                  <span className="material-symbols-outlined text-label-md" aria-hidden="true">
                    replay
                  </span>
                  <span>{t('ask.replayBtn')}</span>
                </button>
              </div>
            )}
          </div>

          {response.is_high_risk && (
            <div className="flex items-center gap-1.5 font-label text-label-md">
              <span className="material-symbols-outlined text-title-md" aria-hidden="true">
                warning
              </span>
              <span>{t('ask.kvkNote')}</span>
            </div>
          )}

          {response.matched_topic === 'weather_match' && <button type="button" className="account-primary"
            onClick={() => weather ? onVoiceNavigate('crops','advisor') : onVoiceNavigate('more',undefined,'weather')}>
              {weather ? t('crops.tabs.advisor') : t('more.sections.weather')} →</button>}
          {!response.fallback_mode && <strong>{response.mode}</strong>}
          <p role="status" className="font-body text-body-md whitespace-pre-line">{response.answer.replaceAll('**', '')}</p>

          {!voice.speechSynthesisSupported && (
            <p className="font-body text-label-sm text-on-surface-muted">{t('ask.ttsUnsupported')}</p>
          )}
        </section>
      )}

      {/* Stitch Voice Prompt Chips */}
      <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
        <h3 className="font-headline text-headline-md text-on-surface">
          {t('ask.voiceExamplesTitle')}
        </h3>
        <div className="flex flex-wrap gap-gutter-sm">
          {Array.isArray(exampleCommands) &&
            exampleCommands.map((cmd) => (
              <button
                disabled={loading} key={cmd}
                type="button"
                onClick={() => {
                  voice.setTranscript(cmd)
                  submitQuery(cmd)
                }}
                className="px-gutter-md py-2 rounded-full bg-surface text-on-surface border border-outline-soft font-body text-body-md hover:bg-mint-container transition-colors duration-150"
              >
                “{cmd}”
              </button>
            ))}
        </div>
      </section>

      {/* Stitch Quick Questions (2 columns) */}
      <section className="flex flex-col gap-gutter-sm">
        <h3 className="font-headline text-headline-md text-on-surface">{t('ask.quickTitle')}</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-sm">
          {quickQuestions.map((q) => (
            <button
              disabled={loading} key={q.id}
              type="button"
              onClick={() => {
                voice.setTranscript(q.question)
                submitQuery(q.question)
              }}
              className="mitra-question text-left p-gutter-md rounded-xl bg-surface-card border border-outline-soft shadow-sm font-body text-body-md text-on-surface hover:border-primary transition-colors duration-150"
            >
              <span>{q.question}</span><span className="material-symbols-outlined" aria-hidden="true">north_east</span>
            </button>
          ))}
        </div>
      </section>
    </div>
  )
}
