import { GeminiControl } from '../components/GeminiControl'
import { consult, connected } from '../api/gemini'
import { TalkingMitra } from '../components/TalkingMitra'
import { recordQuestion } from '../hooks/recordQuestion'
import './talk.css'
import React, { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../api/client'
import { useVoiceAssistant } from '../hooks/useVoiceAssistant'
import type { SupportedLang } from '../i18n'
import type {
  AssistantResponse, ManualWeatherProfile, FieldDay,
  CropsSubTab,
  MoreSection,
  NavTab,
  QuickQuestion,
} from '../types/krishimitra'

interface AskMitraPageProps {
  showLeaf: boolean
  onModeChange: (leaf:boolean) => void
  children: React.ReactNode
  forecast?: FieldDay[]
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
  weather, soil, forecast, showLeaf, onModeChange, children,
  autoListenOnOpen,
  onConsumedAutoListen,
  onVoiceNavigate,
}) => {
  const { t, i18n } = useTranslation()
  const voice = useVoiceAssistant(currentLang)

  const [quickQuestions, setQuickQuestions] = useState<QuickQuestion[]>([])

  const [response, setResponse] = useState<AssistantResponse | null>(null)
  const [voiceActionBanner, setVoiceActionBanner] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const busy = React.useRef(false)
  const log = React.useRef<HTMLDivElement>(null)
  const recorder = React.useRef<ReturnType<typeof recordQuestion>|null>(null)
  const [retryMic,setRetryMic]=useState(false)
  const [recording,setRecording]=useState(false)
  const [history,setHistory]=useState<{mine:boolean,text:string}[]>([])
  const [question,setQuestion]=useState('')
  const listening=recording||voice.isListening
  const greeting=t('talk.hello')
  const answer=response?.answer||voiceActionBanner
  const archive=()=>{
    if(question||answer)setHistory(prev=>[...prev,...(question?[{mine:true,text:question}]:[]),...(answer?[{mine:false,text:answer}]:[])].slice(-30))
    setQuestion('');setResponse(null);setVoiceActionBanner(null)
    voice.setTranscript('');voice.stopSpeaking();setErrorMsg(null);voice.clearVoiceError();setRetryMic(false)
  }
  useEffect(()=>()=>{recorder.current?.cancel();recorder.current=null},[])
  useEffect(()=>{
    const el=log.current
    if(!el)return
    const last=el.lastElementChild as HTMLElement|null
    if(last)el.scrollTop=last.offsetTop-12
  },[question,answer,loading,showLeaf])
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  useEffect(() => {
    api
      .getQuickQuestions(currentLang)
      .then((res) => {
        setQuickQuestions(res.questions)

      })
      .catch(() => setErrorMsg(t('app.loadError')))
  }, [currentLang, t])

  const submitQuery = async (textToSubmit: string) => {
    if (busy.current) return
    const clean = textToSubmit.trim().normalize('NFC')
    // Short greetings and transliterations follow the selected language.
    const localGreeting = /^(?:(?:hi+|hey+|hello+|namaste|namaskar|thanks|ok|bye)(?: (?:krishi ?mitra|mitra))?|(?:tumi|apni|tomar|aap|tum|aapka) .+)[.!?, ]*$/i.test(clean)
    const language = localGreeting ? currentLang : /[\u0980-\u09ff]/.test(clean) ? 'bn' : /[ऀ-ॿ]/.test(clean) ? 'hi' : /[a-z]/i.test(clean) ? 'en' : currentLang
    const replyText = i18n.getFixedT(language)
    setErrorMsg(null)
    setVoiceActionBanner(null)
    if (!clean) {
      setVoiceActionBanner(replyText('voice.emptyCommand'))
      return
    }

    log.current?.closest('.talk-stage')?.scrollIntoView({
      block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth',
    })
    archive();setQuestion(clean)
    busy.current = true
    voice.stopSpeaking()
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

      const cropQuestion = /(?:কোন|কী|কি) (?:ফসল|চাষ)|কী লাগাব|কি লাগাব|कौन.*फसल|क्या उगाऊ|which crop|what (?:crop|should I (?:grow|plant))/i.test(clean)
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
          answer = [replyText('ask.conditions', {...weather}),tip].join('\n')
        }
        setResponse({...guard,answer,matched_topic:'weather_match',mode:replyText('crops.tabs.advisor'),fallback_mode:false})
        voice.speak(answer)
        return
      }
      const isCommand = /^(open|go to|show (?:me|my)|take me|navigate|start)\b|খুল|খোল|দেখাও|खोल|दिखाओ/i.test(clean)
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
      if (!ans.is_high_risk && /আবহাও|weather|मौसम|তাপমাত্রা|temperature|বৃষ্টি হবে|বৃষ্টির সম্ভাবনা|will it rain|बारिश होगी/i.test(clean) &&
          !/চাষ|ফসল|সেচ|crop|plant|irrigat|फसल|खेती/i.test(clean)) {
        const tomorrow = /আগামীকাল|কালকে|^কাল |tomorrow|कल/i.test(clean)
        const chance = forecast?.[tomorrow ? 1 : 0]?.chance
        if (tomorrow || /বৃষ্টি|rain|बारिश/i.test(clean)) {
          ans.answer = chance == null ? replyText('ask.noForecast') :
            replyText(tomorrow ? 'ask.rainTomorrow' : 'ask.rainToday', {chance})
        } else {
          ans.answer = weather ? replyText('ask.conditions', {...weather}) : replyText('account.location')
        }
      }
      else if (connected("chat") && !ans.is_high_risk && !['farm_context','leaf_check','small_talk'].includes(ans.matched_topic)) {
        try {
          const result = await consult(clean,language)
          if (result.kind!=='caution') {
            ans.answer = result.kind==='outside' ? replyText('gem.outside') : [result.answer,...result.steps].join('\n')
            ans.fallback_mode = false
            ans.mode = replyText("nav.ask")
            ans.recommend_kvk = false
          }
        } catch {
          ans.answer = replyText('gem.local')+'\n'+ans.answer
        }
      }
      setResponse(ans)
      voice.speak(ans.answer)
    } catch {
      setErrorMsg(replyText('app.loadError'))
    } finally {
      busy.current = false
      setLoading(false)
    }
  }

  const checkMicrophone = async () => {
    try {
      const stream=await navigator.mediaDevices.getUserMedia({audio:true})
      stream.getTracks().forEach(track=>track.stop())
      setErrorMsg(t('talk.ready'))
    } catch {
      setErrorMsg(t('talk.blocked'))
    }
  }
  const startQuestion = () => {
    setErrorMsg(null);voice.clearVoiceError()

    if(!connected('chat')||!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==='undefined'){
      voice.startListening(text=>void submitQuery(text))
      return
    }
    voice.stopSpeaking();setRecording(true);setRetryMic(false)
    recorder.current=recordQuestion(async audio=>{
      setRecording(false);archive();busy.current=true;setLoading(true)
      const active=recorder.current
      try{
        const result=await consult('',currentLang,undefined,audio)
        if(!active||recorder.current!==active)return
        setQuestion(result.question||'')
        const text=result.kind==='outside'?t('gem.outside'):[result.answer,...result.steps].join('\n')
        setVoiceActionBanner(text)
        void voice.speak(text)
      }catch{setErrorMsg(t('ask.micError'))}
      finally{busy.current=false;setLoading(false)}
    },reason=>{setRecording(false);setErrorMsg(t(reason==='silent'?'ask.micError':'talk.permission'))})
  }
  const autoStart = React.useEffectEvent(startQuestion)
  useEffect(() => {
    if (autoListenOnOpen) {
      onConsumedAutoListen()
      queueMicrotask(autoStart)
    }
  }, [autoListenOnOpen, onConsumedAutoListen])

  useEffect(()=>{
    if(!answer||loading||showLeaf||matchMedia('(prefers-reduced-motion:reduce)').matches)return
    const el=log.current
    const origin=el?.parentElement?.querySelector('#origin')
    const bubble=el?.querySelector<HTMLElement>('.from-mitra')
    if(!origin||!bubble)return
    const a=origin.getBoundingClientRect(),d=bubble.getBoundingClientRect()
  bubble.style.transformOrigin='left top'
  const dot=document.createElement('div')
  dot.style.cssText='position:fixed;z-index:4;background:white;border:2px solid #ffce62;width:26px;height:19px;border-radius:16px;box-shadow:0 4px 12px #31547920;pointer-events:none;left:'+a.x+'px;top:'+a.y+'px'
  document.body.append(dot)
  const x=d.left-a.x+9,y=d.top-a.y+13
  dot.animate([{transform:'scale(.15)'},{transform:`translate(${x*.48}px,${y*.48-28}px) scale(1)`},{transform:`translate(${x}px,${y}px) scale(.8)`}],{duration:490,easing:'ease-in-out'}).onfinish=()=>dot.remove()
  bubble.animate([{opacity:0,transform:'translate(-5px,10px) scale(.5)'},{opacity:1,transform:'none'}],{duration:310,delay:425,fill:'backwards',easing:'ease-out'})

    return ()=>dot.remove()
  },[answer,loading,showLeaf])

  const exampleCommands = t('ask.voiceExamples', { returnObjects: true }) as string[]

  return (
    <div className="flex flex-col gap-gutter-md">
      <div className="talk-heading"><h1>{t('nav.ask')}</h1>
        {!showLeaf&&<button type="button" disabled={loading||listening} aria-label={t('talk.clear')} onClick={()=>{archive();setHistory([])}}><span className="material-symbols-outlined">restart_alt</span></button>}
      </div>
      <div className="help-switch" role="group" aria-label={t('nav.ask')}>
        {[false,true].map(leaf=>(
          <button key={String(leaf)} type="button" aria-pressed={showLeaf===leaf}
            disabled={loading || listening}
            onClick={()=>{voice.stopSpeaking();onModeChange(leaf)}}>
            <span className="material-symbols-outlined" aria-hidden="true">{leaf?'photo_camera':'forum'}</span>
            {t(leaf?'crops.tabs.leaf':'ask.title')}
          </button>
        ))}
      </div>
      {showLeaf&&<GeminiControl feature="leaf" disabled={loading || listening}/>}
      <React.Activity mode={showLeaf?'visible':'hidden'}>{children}</React.Activity>
      <div hidden={showLeaf}>
      <div className="flex flex-col gap-gutter-md">
      <section className="talk-stage">
        <aside>
          {!showLeaf&&<TalkingMitra speaking={voice.isSpeaking} player={voice.mouthLevel}/>}
          <button disabled={listening||loading} onClick={()=>voice.isSpeaking?voice.stopSpeaking():void voice.speak(answer||greeting)}>
            <span className="material-symbols-outlined" aria-hidden="true">{voice.isSpeaking?'stop':'volume_up'}</span>
            {voice.isSpeaking?t('ask.stopBtn'):t('talk.listen')}
          </button>
        </aside>
        <div className="talk-stream" ref={log} role="log" aria-live="polite">
          <p>{greeting}</p>
          {history.map((item,i)=><p className={item.mine?'mine':''} key={i}>{item.text}</p>)}
          {question&&<p className="mine" key={'q'+history.length}>{question}</p>}
          {loading&&<p className="waiting">•••</p>}
          {answer&&<p className="from-mitra" key={'a'+history.length}>{answer.replaceAll('**','')}</p>}
        </div>
        <form className="talk-compose" onSubmit={e=>{e.preventDefault();if(!loading&&!listening)void submitQuery(voice.transcript)}}>
          <button type="button" aria-label={t('ask.photoChip')} disabled={loading||listening} onClick={()=>{voice.stopSpeaking();onModeChange(true)}}><span className="material-symbols-outlined">add_a_photo</span></button>
          <input id="ask-input" aria-label={t('ask.transcriptLabel')} placeholder={t('talk.write')} value={voice.transcript} disabled={loading||listening} maxLength={600} onChange={e=>voice.setTranscript(e.target.value)}/>
          {!showLeaf&&<GeminiControl feature="chat" disabled={loading||listening} onEnable={()=>setRetryMic(!!voice.voiceError)}/>}
          <button className="record" type="button" aria-label={listening?t('ask.micListening'):t('ask.micTap')} aria-pressed={listening} disabled={loading}
            onClick={()=>recording?recorder.current?.stop():voice.isListening?voice.stopListening():startQuestion()}>
            <span className="material-symbols-outlined">{listening?'stop':'mic'}</span>
          </button>
          <button className="send" aria-label={t('ask.sendBtn')} disabled={loading||listening||!voice.transcript.trim()}><span className="material-symbols-outlined">send</span></button>
        </form>
        {listening&&<small role="status">{recording?t('talk.record'):t('ask.micListening')}
          {recording&&<button className="discard" onClick={()=>{recorder.current?.cancel();setRecording(false)}}>{t('talk.cancel')}</button>}</small>}
        {(errorMsg||(!listening&&voice.voiceError&&!loading))&&<small role="alert">
          {errorMsg||t(voice.voiceError==='no-speech'?'ask.micError':'talk.permission')}
          {errorMsg!==t("app.loadError")&&<button type="button" className="check-mic" onClick={checkMicrophone}>{t('talk.check')}</button>}
        </small>}
        {voice.playbackError&&<small role="alert">{t('ask.playbackError')}</small>}
        {response?.is_high_risk&&<small>{t('ask.kvkNote')}</small>}
      </section>
      {response?.matched_topic==='weather_match'&&<button className="account-primary" onClick={()=>weather?onVoiceNavigate('crops','advisor'):onVoiceNavigate('more',undefined,'weather')}>{weather?t('crops.tabs.advisor'):t('more.sections.weather')} →</button>}
      {retryMic&&connected('chat')&&<button className="ask-weather" onClick={startQuestion}>{t('talk.retry')}</button>}
      <button type="button" className="ask-weather" disabled={loading||listening} onClick={()=>void submitQuery(t('account.ask'))}>
        <span aria-hidden="true" className="material-symbols-outlined">partly_cloudy_day</span>{t('account.ask')} →
      </button>
      {/* Stitch Voice Prompt Chips */}
      <section className="bg-surface-card rounded-2xl p-gutter-lg shadow-sm border border-outline-soft flex flex-col gap-gutter-sm">
        <h3 className="font-headline text-headline-md text-on-surface">
          {t('ask.voiceExamplesTitle')}
        </h3>
        <div className="flex flex-wrap gap-gutter-sm">
          {Array.isArray(exampleCommands) &&
            exampleCommands.map((cmd) => (
              <button
                disabled={loading || listening} key={cmd}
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
              disabled={loading || listening} key={q.id}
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
      </div>
    </div>
  )
}
