import { startAuthentication, startRegistration } from '@simplewebauthn/browser'
import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { persistLanguage } from '../i18n'
import './phone-login.css'

const digits = (s: string) => s.replace(/[০-৯०-९]/g, c =>
  String(c.charCodeAt(0) - (c >= '০' ? 2534 : 2406))).replace(/[\s()+-]/g, '')
type Step = 'otp' | 'password' | 'verify' | 'create' | 'recover' | 'reset'
type Status = {enabled: boolean, guest: boolean, preview: boolean}
type Action = 'send' | 'verify' | 'password' | 'set-password'

function deviceId(name: string) {
  const saved = localStorage.getItem(name)
  if (saved) return saved
  const id = Array.from(crypto.getRandomValues(new Uint8Array(32)), n => n.toString(16).padStart(2,'0')).join('')
  localStorage.setItem(name, id)
  return id
}

// Keep the entered number on-device during a preview. Each browser and
// number has a different practice profile, isolated from verified accounts.
async function previewProfile(phone: string) {
  const input = new TextEncoder().encode(deviceId('km-preview-device') + ':' + phone)
  const hash = await crypto.subtle.digest('SHA-256', input)
  return Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2, '0')).join('')
}

const icon = (name: string) => <span className="material-symbols-outlined" aria-hidden="true">{name}</span>

export function PhoneLogin({onLogin}: {onLogin: () => void}) {
  const {t, i18n} = useTranslation()
  const [welcome, setWelcome] = useState(() => new URLSearchParams(location.search).get('login') !== '1')
  const [value, setValue] = useState('')
  const [code, setCode] = useState('')
  const [sample, setSample] = useState('')
  const [step, setStep] = useState<Step>('otp')
  const [resetting, setResetting] = useState(false)
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [show, setShow] = useState(false)
  const [returning, setReturning] = useState(false)
  const [verified, setVerified] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [status, setStatus] = useState<Status | null>(null)
  const [retry, setRetry] = useState(0)
  const [wait, setWait] = useState(0)
  useEffect(() => {
    const preferred = new URLSearchParams(location.search).get('lang')
    if (preferred === 'bn' || preferred === 'en' || preferred === 'hi') {
      void i18n.changeLanguage(preferred)
      persistLanguage(preferred)
    }
    const controller = new AbortController()
    fetch('/api/auth/status', {signal:controller.signal, cache:'no-store'})
      .then(r => { if (!r.ok) throw new Error(); return r.json() })
      .then(data => setStatus(data))
      .catch(() => { if (!controller.signal.aborted) setError('app.loadError') })
    return () => controller.abort()
  }, [retry, i18n])
  useEffect(() => {
    if (!wait) return
    const timer = setTimeout(() => setWait(wait - 1), 1000)
    return () => clearTimeout(timer)
  }, [wait])

  const [alternate,setAlternate] = useState(false)
  const keyMode = status?.guest && !alternate
  async function signInWithDevice(register:boolean) {
    if (busy) return
    if (!/^[6-9]\d{9}$/.test(phone)) return setError('account.invalid')
    setBusy(true)
    setError('')
    async function post(path:string, data:object) {
      const res = await fetch('/api/auth/passkey/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
      if (!res.ok) throw new Error(String(res.status))
      return res.json()
    }
    try {
      const {ticket,options} = await post('start',{phone,register})
      const credential = register ? await startRegistration({optionsJSON:options}) : await startAuthentication({optionsJSON:options})
      const {token} = await post('finish',{ticket,credential})
      enter(token,phone.slice(-4),!register)
    } catch(e) {
      setError(e instanceof Error && e.message==='429' ? 'device.wait':'device.error')
    } finally {setBusy(false)}
  }
  const preview = status?.preview
  const phone = digits(value).replace(/^(?:91|0)(?=\d{10}$)/,'')
  const setup = step === 'create' || step === 'reset'
  const choosing = step === 'otp' || step === 'password'
  const action: Action = setup ? 'set-password' : step === 'verify' ? 'verify' : step === 'password' ? 'password' : 'send'
  const title = {otp:'title', password:'title', verify:'verifyTitle', create:'new', reset:'reset', recover:'reset'}[step]
  const hint = {otp:'intro', password:'passwordIntro', verify:'', create:'newHint', reset:'resetNote', recover:'resetHint'}[step]
  const button = {send:preview ? 'auth.previewSend':'auth.send', password:'account.login', verify:'auth.verify', 'set-password':'auth.save'}[action]

  function change(next: Step) {
    setStep(next)
    setError('')
    setCode('')
    setPassword('')
    setConfirm('')
    setShow(false)
  }
  function enter(token: string, ending: string, known = false) {
    if (known) sessionStorage.setItem('km-ready','1')
    sessionStorage.setItem('km-profile', token)
    sessionStorage.setItem('km-ending', ending)
    onLogin()
  }
  async function submit(kind: Action) {
    if (busy || !(status?.enabled || preview)) return
    setError('')
    if (!/^[6-9]\d{9}$/.test(phone)) return setError('account.invalid')
    if (kind === 'verify' && !/^\d{4,10}$/.test(digits(code))) return setError('account.badCode')
    if (setup && (password.normalize().length < 10 || !password.trim())) return setError('auth.length')
    if (setup && password !== confirm) return setError('auth.mismatch')
    setBusy(true)
    try {
      const number = preview ? {} : {phone}
      const body = kind === 'set-password' ? {password} : kind === 'password' ? {...number,password} :
        kind === 'verify' ? {...number,code:digits(code)} : number
      const headers: Record<string,string> = {'Content-Type':'application/json'}
      if (preview) headers['X-Preview-Profile'] = await previewProfile(phone)
      if (setup) headers['X-Demo-Profile'] = verified
      const res = await fetch('/api/auth/'+kind, {method:'POST', headers, body:JSON.stringify(body)})
      if (!res.ok) {
        if (res.status === 429) return setError('account.wait')
        if (setup && res.status === 401) {
          change('otp')
          setVerified('')
          return setError('auth.expired')
        }
        return setError(res.status >= 500 ? 'account.unavailable' : setup ? 'auth.length' :
          kind === 'password' ? 'auth.wrong' : kind === 'verify' ? 'account.badCode' : 'account.invalid')
      }
      const data = await res.json()
      if (kind === 'send' && data.sent) {
        if (step !== 'verify') setResetting(step === 'recover')
        setSample(data.sample_code || '')
        setWait(preview ? 5 : 60)
        change('verify')
      } else if (kind === 'verify' && data.token && (resetting || !data.has_password)) {
        setReturning(data.new_account === false)
        setVerified(data.token)
        change(resetting ? 'reset' : 'create')
      } else if (setup && data.ok) enter(verified, phone.slice(-4), returning)
      else if (data.token) enter(data.token, phone.slice(-4), data.new_account === false)
      else setError('account.unavailable')
    } catch { setError('app.loadError') }
    finally { setBusy(false) }
  }
  if (welcome) return <WelcomePoster onStart={() => setWelcome(false)}/>
  const passwordField = (repeat: boolean) => {
    const id = repeat ? 'confirm-password' : 'password'
    return <div className="auth-control">
      <label htmlFor={id}>{t(repeat ? 'auth.confirm' : 'auth.password')}</label>
      <div className="auth-field">
        {icon('lock')}
        <input id={id} name={id} type={show ? 'text':'password'} autoComplete={setup ? 'new-password':'current-password'}
          required maxLength={128} disabled={busy} value={repeat ? confirm : password}
          onChange={e => { (repeat ? setConfirm : setPassword)(e.target.value); setError('') }}/>
        {!repeat && <button type="button" aria-label={t(show ? 'auth.hide':'auth.show')}
          onClick={() => setShow(!show)}>{icon(show ? 'visibility_off':'visibility')}</button>}
      </div>
      {!repeat && setup && <small>{t('auth.length')}</small>}
    </div>
  }
  return <main className="auth-scene">
    <div className="auth-shell">
      <aside className="auth-land">
        <div className="auth-brand">{icon('eco')}{t('app.name')}</div>
        <p>{t('app.tagline')}</p>
        <img src="/meadow/farmer.svg" alt=""/>
      </aside>
      <form className="auth-panel" aria-busy={busy} onSubmit={e => {e.preventDefault(); void (keyMode ? signInWithDevice(false) : submit(action))}}>
        <div className="auth-tools">
          {!setup && <button type="button" aria-label={t('auth.back')} disabled={busy} onClick={() => {
            if (step === 'verify') change(resetting ? 'recover':'otp')
            else if (step === 'recover') change('password')
            else setWelcome(true)
          }}>{icon('arrow_back')}</button>}
          <div className="auth-langs" role="group" aria-label={t('account.change')}>
            {(['bn','hi','en'] as const).map(lang => <button key={lang} type="button" lang={lang}
              aria-pressed={i18n.language === lang} onClick={() => {void i18n.changeLanguage(lang); persistLanguage(lang)}}>
              {{bn:'বাংলা',hi:'हिन्दी',en:'EN'}[lang]}</button>)}
          </div>
        </div>
        {setup && <span className="auth-verified">{icon('verified')}{t(preview ? 'auth.previewVerified' : 'auth.verified')} · {phone.slice(-4)}</span>}
        <h1>{t('auth.'+title)}</h1>
        {keyMode ? <p className="auth-hint">{t("device.hint")}</p> : hint && <p className="auth-hint">{t('auth.'+hint)}</p>}
        {choosing && !keyMode && <div className="auth-methods">
          {(['otp','password'] as const).map(method => <button type="button" key={method} disabled={busy}
            aria-pressed={step === method} onClick={() => change(method)}>
            {icon(method === 'otp' ? 'sms':'key')}{t('auth.'+method)}
          </button>)}
        </div>}
        {!setup && step !== 'verify' && <div className="auth-control">
          <label htmlFor="phone">{t('account.phone')}</label>
          <div className="auth-field"><strong>+91</strong>
            <input id="phone" name="username" type="tel" autoComplete={preview ? 'off':'username'} required maxLength={18}
              disabled={busy} inputMode="tel" value={value} aria-invalid={error === 'account.invalid'}
              placeholder="98765 43210" onChange={e => {setValue(e.target.value);setError('')}}/>
          </div>
        </div>}
        {step === 'verify' && <>
          <p className="auth-hint">{!preview && t('account.code')} +91 •••••• {phone.slice(-4)}</p>
          {preview && <p className="auth-sample">{t('auth.previewCode')} <strong>{sample}</strong></p>}
          <div className="auth-control">
            <label htmlFor="otp">{t('auth.otp')}</label>
            <div className="auth-field"><input id="otp" autoFocus inputMode="numeric" autoComplete="one-time-code"
              required maxLength={10} value={code} disabled={busy} onChange={e => {setCode(digits(e.target.value).replace(/\D/g,''));setError('')}}/></div>
          </div>
          <div className="auth-links">
            <button disabled={busy} type="button" onClick={() => change(resetting ? 'recover':'otp')}>{t('account.changePhone')}</button>
            <button type="button" disabled={busy || wait > 0} onClick={() => submit('send')}>{t('account.resend')} {wait > 0 && '('+wait+')'}</button>
          </div>
        </>}
        {(setup || step === 'password') && passwordField(false)}
        {setup && passwordField(true)}
        {step === 'password' && <div className="auth-links"><button type="button" disabled={busy}
          onClick={() => change('recover')}>{t('auth.recover')}</button></div>}
        {!keyMode && preview && step !== 'verify' && <p className="auth-notice">{icon('info')}{t(setup || step === 'password' ? 'auth.previewPass':'auth.preview')}</p>}

        {status && !status.guest && !status.enabled && <p role="alert">{t("account.unavailable")}</p>}
        {error && <p role="alert">{t(error)}</p>}
        {error && !status ? <button className="auth-primary" type="button" onClick={() => {setError('');setRetry(retry+1)}}>{t('auth.retry')}</button> :
          <button type="submit" className="auth-primary" disabled={busy || !(keyMode || status?.enabled || preview)}>
            {busy ? t('auth.busy') : t(keyMode?'device.open':button)}{icon(busy ? 'hourglass_top':'arrow_forward')}
          </button>}
        {keyMode && <button className="auth-secondary" type="button" disabled={busy || !(keyMode || status?.enabled || preview)} onClick={()=>signInWithDevice(true)}>{t('device.first')}</button>}
        {choosing && preview && <button type="button" disabled={busy} onClick={()=>{change('otp');setAlternate(!alternate)}}>{t(keyMode?'auth.previewSend':'device.open')}</button>}
        {setup && <button className="auth-secondary" disabled={busy} type="button" onClick={() => enter(verified,phone.slice(-4), returning)}>{t('account.skip')}</button>}
        {choosing && status?.guest && <button className="auth-secondary" disabled={busy} type="button"
          onClick={() => enter(deviceId('km-guest'),'')}>{t('account.guest')}{icon('chevron_right')}</button>}
        <p className="auth-private">{icon('shield_lock')}{t('auth.privacy')}</p>
      </form>
    </div>
  </main>
}

export function WelcomePoster({onStart}:{onStart:()=>void}) {
  const {t}=useTranslation()
  return <main className="meadow-entry">
    <section className="farmer-poster">
      <p>{t('meadow.welcome')}</p>
      <h1>{t('app.name')}</h1>
      <img src="/meadow/farmer.svg" alt="" fetchPriority="high"/>
      <button className="sun-button" onClick={onStart}>{t('meadow.start')} →</button>
    </section>
  </main>
}
