import {useEffect, useState} from 'react'
import {useTranslation} from 'react-i18next'
import {requestJson} from '../api/client'
import {MeadowTitle} from '../components/MeadowTitle'
import type {HomeSummary} from '../types/krishimitra'
import {amount, estimate} from '../returns'
import './mandi.css'

type Quote = {market:string,district:string,date:string,variety:string,price:number,low:number,high:number}
type Report = {today:string, source:string, records:Quote[], stale:boolean, benchmark:number[] | null}
type Options = {states:string[], crops:string[]}

export function MandiPage({summary}:{summary:HomeSummary}) {
  const {t} = useTranslation()
  const [options,setOptions] = useState<Options>()
  const [failed,setFailed] = useState(false)
  const [state,setState] = useState('West Bengal')
  const [crop,setCrop] = useState('potato')
  const [refresh,setRefresh] = useState(0)
  useEffect(()=>{
    requestJson<Options>('/api/mandi/options').then(data=>{
      setOptions(data)
      const home = data.states.find(s=>s.toLowerCase()===summary.profile?.state.toLowerCase())
      if(home) setState(home)
    }).catch(()=>setFailed(true))
  },[summary.profile?.state, refresh])
  if (!options) return <button onClick={()=>{setFailed(false);setRefresh(n=>n+1)}}>{t(failed?'app.retry':'mandi.loading')}</button>
  return <div className="mandi">
    <MeadowTitle scene="budget" title={t('mandi.title')} subtitle={t('mandi.intro')}/>
    <div className="market-filter">
      <label>{t('mandi.state')}<select value={state} onChange={e=>setState(e.target.value)}>
        {options.states.map(s=><option key={s}>{s}</option>)}
      </select></label>
      <label>{t('mandi.crop')}<select value={crop} onChange={e=>setCrop(e.target.value)}>
        {options.crops.map(s=><option key={s} value={s}>{t('mandi.'+s)}</option>)}
      </select></label>
    </div>
    <Plan key={state+crop} state={state} crop={crop} summary={summary}/>
  </div>
}

function Plan({state,crop,summary}:{state:string,crop:string,summary:HomeSummary}) {
  const {t,i18n} = useTranslation()
  const profile = summary.profile
  const [report,setReport] = useState<Report|null>()
  const [retry,setRetry] = useState(0)
  const [selection,selectMarket] = useState('')
  const marketId = (r:Quote) => JSON.stringify([r.market,r.district,r.variety])
  const [area,setArea] = useState(String(profile?.land_area || 1))
  const [unit,setUnit] = useState<string>(profile?.land_unit || (state==='West Bengal'?'bigha':'acre'))
  const [sqft,setSqft] = useState(profile?.land_unit==='katha'?'720':'14400')
  const [milling,setMilling] = useState('67')
  const [rate,setRate] = useState<string>()
  const [price,setPrice] = useState<string>()
  const [cost,setCost] = useState('')
  const [unsold,setUnsold] = useState('0')
  useEffect(()=>{
    const abort = new AbortController()
    const query = new URLSearchParams({state,crop})
    function load() {
      requestJson<Report>('/api/mandi/prices?'+query,{signal:abort.signal}).then(data=>{
        if(!abort.signal.aborted) setReport(data)
      }).catch(()=>{if(!abort.signal.aborted) setReport(null)})
    }
    load()
    const timer = window.setInterval(load, 30*60*1000)
    return ()=>{abort.abort();window.clearInterval(timer)}
  },[state,crop,retry])
  const loc = i18n.language+'-IN'
  const number = (n:number) => Number.isFinite(n) ? n.toLocaleString(loc,{maximumFractionDigits:2}) : '—'
  const money = (n:number) => Number.isFinite(n) ? '₹'+number(n) : '—'
  const records = report?.records ?? []
  const preferred = records.find(row=>row.district.toLowerCase()===profile?.district?.toLowerCase())
  const q = selection ? records.find(row=>marketId(row)===selection) : preferred ?? records[0]
  const benchmark = report?.benchmark
  const paddy = crop==='paddy-dhan-common'
  const fraction = paddy ? amount(milling)/100 : 1
  const defaultRate = benchmark && fraction>0 && fraction<=1 ? String(+(benchmark[0]/fraction).toFixed(2)) : ''
  const defaultPrice = q && q.date===report?.today && !report.stale ? String(q.price) : ''
  const factor = unit==='hectare' ? 1 : unit==='acre' ? 0.40468564224 : amount(sqft)*0.000009290304
  const ha = amount(area)*factor
  const total = amount(cost)
  const value = estimate(ha,amount(rate ?? defaultRate),amount(unsold),amount(price ?? defaultPrice),total)
  const spent=summary.budget_summary?.total_spent_inr
  const field = (label:string,v:string,set:(s:string)=>void) => <label>{t('mandi.'+label)}
    <input inputMode="decimal" maxLength={12} value={v} placeholder="—" onChange={e=>set(e.target.value)}
      aria-invalid={!!v && !Number.isFinite(amount(v))}/></label>
  const metric = (key:string,n:string) => <div><small>{t('mandi.'+key)}</small><strong>{n}</strong></div>
  const quotes = q ? [['min',q.low],['avg',q.price],['max',q.high]] as const : []
  return <>
    <section className="mandi-board">
      {report===undefined ? <p role="status">{t('mandi.loading')}</p> : records.length && report ? <>
        <label>{t('mandi.market')}<select value={q?marketId(q):''} onChange={e=>{selectMarket(e.target.value);setPrice(undefined)}}>
          {!q && <option value="" disabled>{t("mandi.market")}</option>}
          {report.records.map(r=><option key={marketId(r)} value={marketId(r)}>{r.market} · {r.district} · {r.variety} · {r.date}</option>)}
        </select></label>
        {q && <><div className="mandi-date"><b>{t(q.date===report.today?'mandi.day':'mandi.old')}</b>
        {' · '}{new Date(q.date+'T12:00:00').toLocaleDateString(loc,{dateStyle:'medium'})}</div>
        <div className="mandi-prices">{quotes.map(([k,n])=><button key={k} type="button" onClick={()=>setPrice(String(n))}
          aria-pressed={amount(price ?? defaultPrice)===n}>{metric(k,money(n))}</button>)}</div>
        <div className="mandi-source"><span>₹ / {t('mandi.unit')} · {money(q.price/100)} / {t('mandi.kg')}</span>
          <a href={report.source} target="_blank" rel="noreferrer">Commodity Online</a></div></>}
        {q && q.date!==report.today && <p>{t('mandi.choose')}</p>}
        {report.stale && <p>{t('mandi.stale')}</p>}
      </> : <p role="status">{t('mandi.empty')} <button onClick={()=>{setReport(undefined);setRetry(n=>n+1)}}>{t('app.retry')}</button></p>}
    </section>
    <section className="mandi-plan">
      <h3>{t('mandi.plan')}</h3>
      <div className="market-filter">{field('area',area,setArea)}
        <label>{t('mandi.measure')}<select value={unit} onChange={e=>{setUnit(e.target.value);setSqft(e.target.value==='katha'?'720':'14400')}}>
          {['bigha','katha','acre','hectare'].map(u=><option key={u} value={u}>{t('mandi.'+u)}</option>)}
        </select></label>
      </div>
      {(unit==='bigha'||unit==='katha') && <div className="market-filter">{field('size',sqft,setSqft)}<small>{t('mandi.sizeHint')}</small></div>}
      {paddy && benchmark && <div className="market-filter">{field('milling',milling,v=>{setMilling(v);setRate(undefined)})}<small>{t('mandi.millHint')}</small></div>}
      <div className="market-filter">{field('yield',rate ?? defaultRate,setRate)}{field('lossRate',unsold,setUnsold)}</div>
      {benchmark ? <small><a href="https://www.kaggle.com/datasets/akshatgupta7/crop-yield-in-indian-states-dataset" target="_blank" rel="noreferrer">{t(paddy?'mandi.ricePast':'mandi.past')}</a> · {benchmark[1]}–{benchmark.at(-1)} · {number(benchmark[0])}
        {rate!==undefined && <button onClick={()=>setRate(undefined)}> · {t('mandi.use')}</button>}</small> : report!==undefined && <small>{t('mandi.manual')}</small>}
      <div className="market-filter">{field('price',price ?? defaultPrice,setPrice)}{field('cost',cost,setCost)}</div>
      <small>{t('mandi.costHint')}</small>
      {!!spent && <button className="mandi-import" onClick={()=>setCost(String(spent))}>{t('mandi.expense')} · {money(spent)}</button>}
    </section>
    {value ? <section className="mandi-result" aria-live="polite">
      <div className="market-filter">
        {metric('harvest',number(value.harvest)+' '+t('mandi.unit'))}
        {metric('sale',number(value.sale*100)+' '+t('mandi.kg'))}
        {metric('income',money(value.income))}
        {metric('even',money(value.breakEven)+' / '+t('mandi.unit'))}
      </div>
      {Number.isFinite(value.net) ? <div className={value.net<0?'negative':'positive'}>
        {metric(value.net<0?'loss':value.net>0?'profit':'neutral',money(Math.abs(value.net)))}</div> :
        <p>{t(Number.isFinite(total)?'mandi.price':'mandi.need')}</p>}
      {q && !report?.stale && q.date===report?.today && Number.isFinite(total) && <><h4>{t('mandi.range')}</h4><div className="mandi-prices">
        {quotes.map(([k,n])=><div key={k}>{metric(k,money(n*value.sale-total))}</div>)}</div></>}
    </section> : report!==undefined && <small>{t('mandi.invalid')}</small>}
    <small>{t('mandi.notice')}</small>
  </>
}
