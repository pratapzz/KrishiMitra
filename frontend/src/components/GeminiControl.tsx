import {useEffect,useId,useRef,useState} from 'react'
import {useTranslation} from 'react-i18next'
import {allowCloud, optedIn, refreshUsage, type Feature} from '../api/gemini'
import './usage.css'

export function GeminiControl({disabled,feature,onEnable}:{disabled:boolean,feature:Feature,onEnable?:()=>void}){
  const {t}=useTranslation()
  const [data,set]=useState<Awaited<ReturnType<typeof refreshUsage>>>()
  const [on,check]=useState(optedIn)
  const [open,toggle]=useState(false)
  const root=useRef<HTMLDivElement>(null)
  const button=useRef<HTMLButtonElement>(null)
  const id=useId()
  useEffect(()=>{
    const update=()=>{refreshUsage().then(set).catch(()=>set(undefined))}
    update()
    window.addEventListener('mitra-usage',update)
    window.addEventListener('focus',update)
    return ()=>{
      window.removeEventListener('mitra-usage',update)
      window.removeEventListener('focus',update)
    }
  },[])
  useEffect(()=>{
    if(!open)return
    const outside=(e:PointerEvent)=>{if(!root.current?.contains(e.target as Node))toggle(false)}
    document.addEventListener('pointerdown',outside)
    return ()=>document.removeEventListener('pointerdown',outside)
  },[open])
  if(!data)return null
  const {remaining,limit}=data[feature]
  const left=data.enabled?t('signin.left',{remaining,limit}):t('signin.basic')
  return <div ref={root} className={'usage-wrap usage-'+feature}
    onBlur={e=>{if(!e.currentTarget.contains(e.relatedTarget))toggle(false)}}
    onKeyDown={e=>{if(e.key==='Escape'){toggle(false);button.current?.focus()}}}>
    <button type="button" ref={button} className="usage-trigger" aria-expanded={open} aria-controls={id}
      aria-label={t('signin.'+feature)+' · '+left} onClick={()=>toggle(!open)}>
      <svg width="26" height="26" viewBox="0 0 32 32" fill="none" aria-hidden="true">
        <circle cx="16" cy="16" r="12" stroke="#d7e3ec" strokeWidth="3.5"/>
        <circle cx="16" cy="16" r="12" pathLength="100" stroke={remaining<=1?'#bb5437':'#225476'}
          strokeWidth="3.5" strokeLinecap="round" transform="rotate(-90 16 16)"
          strokeDasharray={(data.enabled&&limit?100*remaining/limit:0)+' 100'}/>
        <path d="M16 8Q17 15 23 16Q17 17 16 24Q15 17 9 16Q15 15 16 8" fill={on?'#dc8a0b':'#72879b'}/>
      </svg>
    </button>
    {feature==='leaf'&&<span onClick={()=>toggle(!open)}>{t('signin.leaf')}</span>}
    <div id={id} className="usage-card" data-open={open}>
      <strong>{t('signin.'+feature)}</strong>
      <div aria-live="polite">{left}</div>
      {data.enabled&&!remaining&&<p>{t('signin.reset')}</p>}
      {data.enabled&&feature==='chat'&&<label><input type="checkbox" disabled={disabled} checked={on}
        onChange={e=>{check(e.target.checked);allowCloud(e.target.checked);if(e.target.checked)onEnable?.()}}/>{t('signin.consent')}</label>}
    </div>
  </div>
}
