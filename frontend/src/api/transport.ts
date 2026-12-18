const serviceOrigin = 'https://krishimitra-india.onrender.com'

// Android packages the web UI locally. Network calls still go to the farm service.
export function serviceFetch(path:string, options:RequestInit = {}) {
  const bridge = (window as Window & {Capacitor?:{isNativePlatform?:()=>boolean}}).Capacitor
  if (!bridge?.isNativePlatform?.()) return fetch(path, options)
  if (!path.startsWith('/api/')) throw new Error('Invalid service path')
  return fetch(serviceOrigin+path, {...options,credentials:'include'})
}

// Capacitor's patched fetch treats an unspecified response type as text.
// Request binary audio explicitly so WAV bytes survive the Android bridge.
type NativeHttp = {request(options: object): Promise<{status:number, data:string}>}
export async function speechAudio(text:string,signal:AbortSignal){
  const path='/api/assistant/speech'
  const headers={'Content-Type':'application/json'}
  const bridge=(window as Window & {Capacitor?:{Plugins?:{CapacitorHttp?:NativeHttp},isNativePlatform?:()=>boolean}}).Capacitor
  const http=bridge?.Plugins?.CapacitorHttp
  if(bridge?.isNativePlatform?.() && http){
    const result=await http.request({url:serviceOrigin+path,method:'POST',headers,data:{text},
      responseType:'arraybuffer',connectTimeout:15000,readTimeout:40000})
    if(signal.aborted||result.status!==200)throw Error('Speech unavailable')
    const bytes=Uint8Array.from(atob(result.data),c=>c.charCodeAt(0))
    if(String.fromCharCode(...bytes.slice(0,4))!=='RIFF')throw Error('Invalid audio')
    return new Blob([bytes],{type:'audio/wav'})
  }
  const response=await serviceFetch(path,{method:'POST',signal,headers,body:JSON.stringify({text})})
  if(!response.ok)throw Error('Speech unavailable')
  return response.blob()
}
