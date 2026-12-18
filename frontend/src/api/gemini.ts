import {requestJson} from './client'
export type Feature='chat'|'leaf'
type Usage={enabled:boolean}&Record<Feature,{remaining:number;limit:number}>
let usage:Usage|undefined
let allowed=false
export const availability=(feature:Feature)=>!usage?.enabled?'offline':usage[feature].remaining>0?'ready':'limit'
export const connected=(feature:Feature)=>allowed&&availability(feature)==='ready'
export function allowCloud(on:boolean){allowed=on}
export const optedIn=()=>allowed
export async function refreshUsage(){
  usage=await requestJson<Usage>('/api/help/usage',{signal:AbortSignal.timeout(6000)})
  return usage
}
export async function consult(text:string,language:string,photo?:string,audio?:string,onePhoto=false){
  if(!(photo&&onePhoto&&availability('leaf')==='ready')&&!connected(photo?'leaf':'chat'))throw Error()
  try{
    return await requestJson<{kind:'farm'|'outside'|'caution',answer:string,steps:string[],question?:string}>('/api/help/answer',{
      method:'POST',body:JSON.stringify({text,language,photo,audio}),signal:AbortSignal.timeout(30000)})
  }finally{window.dispatchEvent(new Event('mitra-usage'))}
}
