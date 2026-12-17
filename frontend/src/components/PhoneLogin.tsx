import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'

const digits = (s:string) => s.replace(/[০-৯०-९]/g,c=>String(c.charCodeAt(0)-(c>='০'?2534:2406))).replace(/[\s()+-]/g,'')

export function PhoneLogin({onLogin}: {onLogin: () => void}) {
  const {t} = useTranslation()
  const [welcome,setWelcome]=useState(true)
  const [value,setValue] = useState('')
  const [code,setCode] = useState('')
  const [sent,setSent] = useState(false)
  const [busy,setBusy] = useState(false)
  const [error,setError] = useState('')
  const [enabled,setEnabled] = useState<boolean>()
  const [wait,setWait] = useState(0)
  useEffect(()=>{
    fetch('/api/auth/status').then(r=>r.json()).then(r=>r.enabled || r.guest ? setEnabled(r.enabled) : setError("account.unavailable"))
      .catch(()=>setError('app.loadError'))
  },[])
  useEffect(()=>{
    if (!wait) return
    const timer = setTimeout(()=>setWait(wait-1),1000)
    return ()=>clearTimeout(timer)
  },[wait])
  const phone = digits(value).replace(/^91(?=\d{10}$)/,'')
  function enter(token:string,ending:string){
    sessionStorage.setItem('km-profile',token)
    sessionStorage.setItem('km-ending',ending)
    onLogin()
  }
  async function submit(check:boolean){
    setError('')
    if (!/^[6-9]\d{9}$/.test(phone)) return setError('account.invalid')
    setBusy(true)
    try {
      const res = await fetch('/api/auth/'+(check?'verify':'send'),{
        method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({phone,code:digits(code)})
      })
      if (!res.ok) return setError(res.status===429?'account.wait':res.status===400?'account.badCode':'account.unavailable')
      const body = await res.json()
      if (check && body.token) enter(body.token,phone.slice(-4))
      else if (body.sent) {setSent(true);setWait(60);setCode('')}
      else setError('account.unavailable')
    } catch {setError('app.loadError')} finally {setBusy(false)}
  }
  if(welcome) return <WelcomePoster onStart={()=>setWelcome(false)}/>
  return <main className="login-scene meadow-login">
    <form className="login-panel" onSubmit={e=>{e.preventDefault();if(enabled && !busy) void submit(sent)}}>
      <div className="login-emblem"><span className="material-symbols-outlined">eco</span></div>
      <h1>{t('app.name')}</h1>
      <p>{t('app.tagline')}</p>
      {!sent ? <>
        <label htmlFor="phone">{t('account.phone')}</label>
        <div className="phone-field"><strong>+91</strong>
          <input id="phone" type="tel" autoComplete="tel-national" required maxLength={18} disabled={busy}
            placeholder="98765 43210" value={value} onChange={e=>{setValue(e.target.value);setError('')}}/>
        </div>
      </> : <>
        <label htmlFor="otp">{t('account.code')} •••• {phone.slice(-4)}</label>
        <div className="phone-field"><input autoFocus id="otp" inputMode="numeric" autoComplete="one-time-code"
          required maxLength={10} value={code} onChange={e=>setCode(e.target.value)}/></div>
        <div className="login-links">
          <button disabled={busy} type="button" onClick={()=>{setSent(false);setCode('');setError('')}}>{t('account.changePhone')}</button>
          <button type="button" disabled={busy||wait>0} onClick={()=>submit(false)}>{t('account.resend')} {wait||''}</button>
        </div>
      </>}
      {error && <p role="alert">{t(error)}</p>}
      <button disabled={busy || !enabled} className="account-primary">{busy?'…':t(sent?'account.verify':'account.send')} →</button>
      {enabled===false && <><small>{t('account.unavailable')}</small>
        <button type="button" className="guest-link" onClick={()=>{
          const id=localStorage.getItem('km-guest') || crypto.randomUUID().replaceAll('-','')+crypto.randomUUID().replaceAll('-','')
          localStorage.setItem('km-guest',id)
          enter(id,'')
        }}>{t('account.guest')} →</button></>}
    </form>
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
