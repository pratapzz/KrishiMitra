import {PasswordPortrait} from './PasswordPortrait'
import {FarmerPortrait} from '../components/FarmerPortrait'
import {useState, useEffect, useRef} from 'react'
import {useTranslation} from 'react-i18next'
import {persistLanguage} from '../i18n'
import './phone-login.css'

declare global {
  interface Window {
    google?: {accounts:{id:{
      initialize:(params:{client_id:string,nonce:string,auto_select:boolean,callback:(r:{credential:string})=>void})=>void
      renderButton:(node:HTMLElement, opts:Record<string,string|number>)=>void
      disableAutoSelect:()=>void
    }}}
  }
}
let library:Promise<void>|undefined
function loadGoogle(){
  if(!library) library=new Promise<void>((resolve,reject)=>{
    const script=document.createElement('script')
    script.src='https://accounts.google.com/gsi/client'
    script.onload=()=>resolve()
    script.onerror=()=>{library=undefined;reject()}
    document.head.appendChild(script)
  })
  return library
}
const icon=(name:string)=><span className="material-symbols-outlined" aria-hidden="true">{name}</span>
type Step={first:boolean,challenge:string}
async function post(path:string,body:object){
  const r=await fetch('/api/auth/google/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
  if(!r.ok)throw Error()
  return r.json()
}
export function GoogleLogin({onLogin}:{onLogin:()=>void}){
  const {t,i18n}=useTranslation()
  const [welcome,setWelcome]=useState(()=>new URLSearchParams(location.search).get('login')!=='1')
  const [step,setStep]=useState<Step|null>(null)
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const [available,setAvailable]=useState<boolean>()
  const [remember,setRemember]=useState(true)
  const [visibleField,setVisibleField]=useState<string|null>(null)
  const [retry,setRetry]=useState(0)
  const button=useRef<HTMLDivElement>(null)
  function enter(token:string){
    for(const k of ['km-ready','km-ending','km-weather-town','km-place'])sessionStorage.removeItem(k)
    sessionStorage.setItem('km-profile',token)
    onLogin()
  }
  useEffect(()=>{
    const pref=new URLSearchParams(location.search).get('lang')
    if(pref==='bn'||pref==='hi'||pref==='en')void i18n.changeLanguage(pref)
  },[i18n])
  useEffect(()=>{
    if(welcome||step)return
    let active=true
    async function setup(){
      const cfg=await (await fetch('/api/auth/google/config',{cache:'no-store'})).json()
      if(!active)return
      if(!cfg.client_id){setAvailable(false);return}
      await loadGoogle()
      if(!active||!button.current)return
      const google=window.google!.accounts.id
      google.initialize({...cfg,auto_select:false,callback:async({credential})=>{
        if(!active)return
        setBusy(true);setError('')
        try{const data=await post('verify',{credential});if(active){setVisibleField(null);setStep(data)}}
        catch{setError('signin.failed');setRetry(n=>n+1)}
        finally{setBusy(false)}
      }})
      google.renderButton(button.current,{type:'standard',theme:'outline',size:'large',shape:'pill',text:'continue_with',locale:i18n.language,width:Math.min(320,button.current.clientWidth)})
      setAvailable(true)
    }
    setup().catch(()=>{if(active)setAvailable(false)})
    return ()=>{active=false}
  },[welcome,step,retry,i18n.language])
  if(welcome)return <WelcomePoster onStart={()=>setWelcome(false)}/>
  return <main className="auth-scene"><div className="auth-shell">
    <aside className="auth-land"><div className="auth-brand"><img src="/krishimitra-logo.png?v=mitra" alt=""/>{t('app.name')}</div>
      <p>{t('app.tagline')}</p>{step?<PasswordPortrait covered={visibleField===null}/>:<FarmerPortrait/>}</aside>
    <form className="auth-panel" aria-busy={busy} onSubmit={async e=>{
      e.preventDefault()
      if(!step||busy)return
      const data=new FormData(e.currentTarget)
      const password=String(data.get('password'))
      const confirm=step.first?String(data.get('confirm')):undefined
      if(step.first&&password!==confirm)return setError('auth.mismatch')
      if(!password.trim())return setError('signin.hint')
      setBusy(true);setError('')
      try{
        const result=await post('unlock',{challenge:step.challenge,password,confirm,remember})
        if(result.retry){setVisibleField(null);setStep({...step,challenge:result.retry});setError('signin.wrong')}
        else enter(result.token)
      }catch{setStep(null);setError('signin.failed')}
      finally{setBusy(false)}
    }}>
      <div className="auth-tools"><button type="button" disabled={busy} aria-label={t('auth.back')} onClick={()=>{setError('');if(step)setStep(null);else setWelcome(true)}}>{icon('arrow_back')}</button>
        <div className="auth-langs">{(['bn','hi','en'] as const).map(lang=><button key={lang} type="button" aria-pressed={i18n.language===lang} onClick={()=>{void i18n.changeLanguage(lang);persistLanguage(lang)}}>{{bn:'বাংলা',hi:'हिन्दी',en:'EN'}[lang]}</button>)}</div>
      </div>
      <h1>{t(step?step.first?'auth.new':'signin.returning':'signin.title')}</h1>
      {step?<><p className="auth-hint">{t(step.first?'signin.hint':'signin.appOnly')}</p>
        {(step.first?['password','confirm']:['password']).map(k=><div className="auth-control" key={k}><label htmlFor={k}>{t('auth.'+k)}</label>
          <span className="auth-field">{icon('lock')}<input id={k} name={k} onFocus={()=>setVisibleField(old=>old===k?k:null)} type={visibleField===k?'text':'password'} required minLength={10} maxLength={128} autoComplete={step.first?'new-password':'current-password'}/>
          <button type="button" aria-label={t(visibleField===k?'signin.hide':'signin.show')} aria-pressed={visibleField===k} onClick={()=>setVisibleField(old=>old===k?null:k)}>{icon(visibleField===k?'visibility_off':'visibility')}</button></span>
        </div>)}
        <label className="remember-device"><input type="checkbox" checked={remember} onChange={e=>setRemember(e.target.checked)}/>{t('signin.remember')}</label>
        <button className="auth-primary" disabled={busy}>{t('signin.continue')}{icon('arrow_forward')}</button>
      </>:<>
        <p className="auth-hint">{t('signin.note')}</p>
        <div ref={button} style={{display:'flex',justifyContent:'center',marginTop:24}}/>
        {!available&&<button className="auth-primary" type="button" disabled={available===undefined} onClick={()=>{setAvailable(undefined);setRetry(n=>n+1)}}>{t('signin.google')}</button>}
        {available===false&&<p className="auth-notice">{t('signin.missing')}</p>}
        <button className="auth-secondary" type="button" disabled={busy} onClick={()=>{
          const guest=localStorage.getItem('km-guest')||crypto.randomUUID().replaceAll('-','')+crypto.randomUUID().replaceAll('-','')
          localStorage.setItem('km-guest',guest);enter(guest)
        }}>{t('account.guest')}{icon('chevron_right')}</button>
      </>}
      {error&&<p role="alert">{t(error)}</p>}
    </form></div></main>
}
export function WelcomePoster({onStart}:{onStart:()=>void}) {
  const {t}=useTranslation()
  return <main className="meadow-entry">
    <section className="farmer-poster">
      <p>{t('meadow.welcome')}</p>
      <h1>{t('app.name')}</h1>
      <FarmerPortrait/>
      <button className="sun-button" onClick={onStart}>{t('meadow.start')} →</button>
    </section>
  </main>
}
