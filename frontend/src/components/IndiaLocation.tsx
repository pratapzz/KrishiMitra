import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import directory from '../india.json'

const states: Record<string, Record<string,string>> = directory

function PlaceField({label, value, options, change, disabled, className, loading}: {
  label:string, value:string, options:string[], change:(value:string)=>void,
  disabled?:boolean, className:string, loading?:boolean
}) {
  const {t} = useTranslation()
  const [manual,setManual] = useState(false)
  const [query,setQuery] = useState('')
  const filtered = query ? options.filter(name => name === value || name.toLowerCase().includes(query.trim().toLowerCase())) : options
  return <div className="flex flex-col gap-gutter-xs min-w-0">
    <span className="font-label text-label-md text-on-surface">{label}</span>
    {options.length > 100 && !manual && <input type="search" className={className}
      placeholder={t('farm.filterPlace')} aria-label={t('farm.filterPlace')} value={query}
      onChange={e=>setQuery(e.target.value)} />}
    <select aria-label={label} disabled={disabled || loading} className={className + ' min-w-0 w-full truncate disabled:opacity-60'}
      value={manual ? '__other' : value} onChange={e=>{
        const other = e.target.value === '__other'
        setManual(other)
        change(other ? '' : e.target.value)
        setQuery('')
      }}>
      <option value="">{loading ? '…' : t('farm.selectPlace')}</option>
      {value && !options.includes(value) && <option>{value}</option>}
      {filtered.map(name=><option key={name}>{name}</option>)}
      <option value="__other">{t('farm.otherPlace')}</option>
    </select>
    {manual && <input aria-label={label} className={className} value={value} onChange={e=>change(e.target.value)} />}
  </div>
}

export function IndiaLocation({state,district,village,onChange,className}: {
  state:string,district:string,village:string,onChange:(s:string,d:string,v:string)=>void,className:string
}) {
  const {t} = useTranslation()
  const districts = Object.hasOwn(states,state) ? states[state] : {}
  const file = Object.hasOwn(districts,district) ? districts[district] : ''
  const [data,setData] = useState<{file:string,names:string[]}>()
  useEffect(()=>{
    if (!file) return
    const controller = new AbortController()
    fetch('/india/'+file+'.json',{signal:controller.signal})
      .then(r=>r.json()).then(names=>setData({file,names:Array.isArray(names)?names:[]}))
      .catch(()=>{if (!controller.signal.aborted) setData({file,names:[]})})
    return ()=>controller.abort()
  },[file])
  return <>
    <PlaceField label={t('farm.stateLabel')} value={state} options={Object.keys(states)}
      className={className} change={s=>onChange(s,'','')} />
    <PlaceField key={'district'+state} label={t('farm.districtLabel')} value={district} options={Object.keys(districts)}
      disabled={!state} className={className} change={d=>onChange(state,d,'')} />
    <PlaceField key={'place'+state+':'+district} label={t('farm.villageLabel')} value={village}
      options={data?.file===file ? data.names : []} loading={!!file && data?.file!==file}
      disabled={!district} className={className} change={v=>onChange(state,district,v)} />
  </>
}
