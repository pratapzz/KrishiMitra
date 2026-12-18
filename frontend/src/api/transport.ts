// Android packages the web UI locally. Network calls still go to the farm service.
export function serviceFetch(path:string, options:RequestInit = {}) {
  const bridge = (window as Window & {Capacitor?:{isNativePlatform?:()=>boolean}}).Capacitor
  if (!bridge?.isNativePlatform?.()) return fetch(path, options)
  if (!path.startsWith('/api/')) throw new Error('Invalid service path')
  return fetch('https://krishimitra-ciya.onrender.com'+path, {...options,credentials:'include'})
}
