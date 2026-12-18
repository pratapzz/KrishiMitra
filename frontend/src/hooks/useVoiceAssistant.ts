import {speechAudio} from '../api/transport'
import { useCallback, useEffect, useRef, useState } from 'react'
import type { SupportedLang } from '../i18n'

type DeviceSpeech={speak(options:{text:string,locale:string}):Promise<void>,stop():Promise<void>}
const deviceSpeech=(window as Window & {Capacitor?:{Plugins?:{MitraSpeech?:DeviceSpeech}}}).Capacitor?.Plugins?.MitraSpeech

const LOCALE_MAP: Record<SupportedLang, string> = {
  en: 'en-IN',
  hi: 'hi-IN',
  bn: 'bn-IN',
}

interface SpeechRecognitionAlternativeLike {
  transcript: string
}

interface SpeechRecognitionResultLike {
  isFinal: boolean
  0: SpeechRecognitionAlternativeLike
}

interface SpeechRecognitionEventLike {
  results: ArrayLike<SpeechRecognitionResultLike>
}

interface SpeechRecognitionErrorEventLike {
  error: string
}

interface SpeechRecognitionLike {
  lang: string
  interimResults: boolean
  maxAlternatives: number
  continuous: boolean
  onresult: ((ev: SpeechRecognitionEventLike) => void) | null
  onerror: ((ev: SpeechRecognitionErrorEventLike) => void) | null
  onend: (() => void) | null
  start: () => void
  stop: () => void
}

type SpeechRecognitionCtor = new () => SpeechRecognitionLike

function getSpeechRecognitionCtor(): SpeechRecognitionCtor | null {
  const win = window as unknown as {
    SpeechRecognition?: SpeechRecognitionCtor
    webkitSpeechRecognition?: SpeechRecognitionCtor
  }
  return win.SpeechRecognition || win.webkitSpeechRecognition || null
}

export function useVoiceAssistant(lang: SupportedLang) {
  const recognitionRef = useRef<SpeechRecognitionLike | null>(null)
  const [hasLastSpoken, setHasLastSpoken] = useState(false)
  const lastSpokenRef = useRef<string>('')

  const [isListening, setIsListening] = useState(false)
  const [isSpeaking, setIsSpeaking] = useState(false)
  const [transcript, setTranscript] = useState('')
  const [voiceError, setVoiceError] = useState<string | null>(null)

  const speechRecognitionSupported =
    typeof window !== 'undefined' && getSpeechRecognitionCtor() !== null
  const speechSynthesisSupported =
    typeof Audio !== 'undefined' || 'speechSynthesis' in window

  const audio = useRef<HTMLAudioElement | null>(null)
  const mouthLevel = useRef<(()=>number)|null>(null)
  const playback = useRef<AbortController | null>(null)
  const cached = useRef<{text: string, url: string} | null>(null)
  const [playbackError, setPlaybackError] = useState(false)
  const stopSpeaking = useCallback(() => {
    playback.current?.abort()
    audio.current?.pause()
    mouthLevel.current=null
    void deviceSpeech?.stop().catch(()=>{})
    window.speechSynthesis?.cancel()
    setIsSpeaking(false)
    setPlaybackError(false)
  }, [])

  const speak = useCallback(async (rawText: string) => {
    const clean = rawText.replace(/\*\*|\x60/g, '').trim()
    if (!clean) return
    stopSpeaking()
    const controller = new AbortController()
    playback.current = controller
    const { signal } = controller
    lastSpokenRef.current = clean
    setHasLastSpoken(true)
    setIsSpeaking(true)
    const language = /[\u0980-\u09ff]/.test(clean) ? 'bn' : /[\u0900-\u097f]/.test(clean) ? 'hi' : 'en'
    const synth = window.speechSynthesis
    const locale = LOCALE_MAP[language]
    const voices = synth?.getVoices() ?? []
    const voice = voices.find(v=>v.lang.startsWith(language) && /Aman|Ravi|Prabhat|Madhur|Andrew|Daniel|\bmale\b/i.test(v.name)) ?? voices.find(v => v.lang === locale) ??
      voices.find(v => v.lang.toLowerCase().split(/[-_]/)[0] === language)
    const failed = () => {
      if (!signal.aborted) {
        setIsSpeaking(false)
        setPlaybackError(true)
      }
    }
    const done = () => { if (!signal.aborted) setIsSpeaking(false) }
    let fallbackStarted=false
    const native = () => {
      if(signal.aborted||fallbackStarted)return
      fallbackStarted=true
      if(deviceSpeech){
        void deviceSpeech.speak({text:clean,locale}).then(done,failed)
        return
      }
      if (!synth || (language === 'bn' && !voice)) return failed()
      const utterance = new SpeechSynthesisUtterance(clean)
      utterance.lang = locale
      utterance.voice = voice ?? null
      utterance.rate = 0.95
      utterance.onend = done
      utterance.onerror = failed
      synth.speak(utterance)
    }
    if (language !== 'bn') return native()
    try {
      if (cached.current?.text !== clean) {
        const blob = await speechAudio(clean,signal)
        if (signal.aborted) return
        if (cached.current) URL.revokeObjectURL(cached.current.url)
        cached.current = {text: clean, url: URL.createObjectURL(blob)}
      }
      const player = new Audio(cached.current.url)
      player.onended = done
      player.onerror = native
      audio.current = player
      mouthLevel.current=()=>player.paused?0:Math.abs(Math.sin(player.currentTime*16))
      void fetch(cached.current.url).then(r=>r.arrayBuffer()).then(buf=>{
        if(signal.aborted||buf.byteLength<46)return
        const samples=new Int16Array(buf,44)
        const rate=new DataView(buf).getUint32(24,true)
        mouthLevel.current=()=>{
          if(player.paused)return 0
          const start=Math.floor(player.currentTime*rate)
          let power=0
          for(let i=start;i<start+512;i++)power+=(samples[i]||0)**2
          return Math.min(1,Math.sqrt(power/512)/2400)
        }
      }).catch(()=>{})

      await player.play()
    } catch {
      if (!signal.aborted) native()
    }
  }, [stopSpeaking])

  const stopListening = useCallback(() => {
    try {
      recognitionRef.current?.stop()
    } catch {
      // Ignore already-stopped recognition
    }
    setIsListening(false)
  }, [])

  const startListening = useCallback((onFinal?: (text: string) => void) => {
    stopSpeaking()
    setVoiceError(null)
    const Ctor = getSpeechRecognitionCtor()
    if (!Ctor) {
      setVoiceError('unsupported')
      return
    }

    try {
      const recognition = new Ctor()
      recognition.lang = LOCALE_MAP[lang] || 'en-IN'
      recognition.interimResults = true
      recognition.maxAlternatives = 1
      recognition.continuous = false

      let submitted = false
      recognition.onresult = (event: SpeechRecognitionEventLike) => {
        if (submitted || recognitionRef.current !== recognition) return
        const parts: string[] = []
        for (let i = 0; i < event.results.length; i += 1) {
          parts.push(event.results[i][0].transcript)
        }
        const text = parts.join(' ').trim()
        setTranscript(text)
        if (text && Array.from(event.results).every(result => result.isFinal)) {
          submitted = true
          setIsListening(false)
          onFinal?.(text)
        }
      }

      recognition.onerror = (event: SpeechRecognitionErrorEventLike) => {
        if (submitted || recognitionRef.current !== recognition) return
        setVoiceError(event.error || 'speech_error')
        setIsListening(false)
      }

      recognition.onend = () => {
        if (recognitionRef.current !== recognition) return
        recognitionRef.current = null
        setIsListening(false)
      }

      recognitionRef.current = recognition
      setIsListening(true)
      recognition.start()
    } catch {
      setVoiceError('speech_error')
      setIsListening(false)
    }
  }, [lang, stopSpeaking])

  const replay = useCallback(() => {
    if (lastSpokenRef.current) {
      speak(lastSpokenRef.current)
    }
  }, [speak])

  useEffect(() => {
    return () => {
      stopListening()
      recognitionRef.current = null
      stopSpeaking()
      if (cached.current) URL.revokeObjectURL(cached.current.url)
      cached.current = null
    }
  }, [stopListening, stopSpeaking])

  return {
    mouthLevel,
    speechRecognitionSupported,
    speechSynthesisSupported,
    isListening,
    isSpeaking,
    transcript,
    setTranscript,
    voiceError,
    clearVoiceError:()=>setVoiceError(null),
    playbackError,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
    replay,
    hasLastSpoken,
  }
}
