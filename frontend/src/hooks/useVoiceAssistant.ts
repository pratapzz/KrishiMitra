import { useCallback, useEffect, useRef, useState } from 'react'
import type { SupportedLang } from '../i18n'

const LOCALE_MAP: Record<SupportedLang, string> = {
  en: 'en-IN',
  hi: 'hi-IN',
  bn: 'bn-IN',
}

interface SpeechRecognitionAlternativeLike {
  transcript: string
}

interface SpeechRecognitionResultLike {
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
    typeof window !== 'undefined' && 'speechSynthesis' in window

  const stopListening = useCallback(() => {
    try {
      recognitionRef.current?.stop()
    } catch {
      // Ignore already-stopped recognition
    }
    setIsListening(false)
  }, [])

  const startListening = useCallback(() => {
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

      recognition.onresult = (event: SpeechRecognitionEventLike) => {
        const parts: string[] = []
        for (let i = 0; i < event.results.length; i += 1) {
          parts.push(event.results[i][0].transcript)
        }
        setTranscript(parts.join(' ').trim())
      }

      recognition.onerror = (event: SpeechRecognitionErrorEventLike) => {
        setVoiceError(event.error || 'speech_error')
        setIsListening(false)
      }

      recognition.onend = () => {
        setIsListening(false)
      }

      recognitionRef.current = recognition
      setIsListening(true)
      recognition.start()
    } catch {
      setVoiceError('speech_error')
      setIsListening(false)
    }
  }, [lang])

  const stopSpeaking = useCallback(() => {
    if (speechSynthesisSupported) {
      window.speechSynthesis.cancel()
    }
    setIsSpeaking(false)
  }, [speechSynthesisSupported])

  const speak = useCallback(
    (rawText: string) => {
      if (!speechSynthesisSupported || !rawText.trim()) return
      const clean = rawText.replace(/\*\*/g, '').replace(/`/g, '')
      lastSpokenRef.current = clean
      setHasLastSpoken(true)

      window.speechSynthesis.cancel()
      const utterance = new SpeechSynthesisUtterance(clean)
      const spokenLang = /[অ-৿]/.test(clean) ? 'bn' : /[ऀ-ॿ]/.test(clean) ? 'hi' : /[a-z]/i.test(clean) ? 'en' : lang
      const targetLocale = LOCALE_MAP[spokenLang] || 'en-IN'
      utterance.lang = targetLocale
      utterance.rate = 0.95

      const voices = window.speechSynthesis.getVoices()
      const exactVoice = voices.find((v) => v.lang.toLowerCase() === targetLocale.toLowerCase())
      const prefixVoice = voices.find((v) =>
        v.lang.toLowerCase().startsWith(spokenLang.toLowerCase()),
      )
      if (exactVoice || prefixVoice) {
        utterance.voice = exactVoice || prefixVoice || null
      }

      utterance.onstart = () => setIsSpeaking(true)
      utterance.onend = () => setIsSpeaking(false)
      utterance.onerror = () => setIsSpeaking(false)

      window.speechSynthesis.speak(utterance)
    },
    [lang, speechSynthesisSupported],
  )

  const replay = useCallback(() => {
    if (lastSpokenRef.current) {
      speak(lastSpokenRef.current)
    }
  }, [speak])

  useEffect(() => {
    return () => {
      stopListening()
      stopSpeaking()
    }
  }, [stopListening, stopSpeaking])

  return {
    speechRecognitionSupported,
    speechSynthesisSupported,
    isListening,
    isSpeaking,
    transcript,
    setTranscript,
    voiceError,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
    replay,
    hasLastSpoken,
  }
}
