import {useEffect,useRef} from 'react'
import {farmerArt} from './farmerArt'

export function FarmerPortrait(){
  const ref=useRef<HTMLCanvasElement>(null)
  useEffect(()=>{
    const canvas=ref.current!
    void farmerArt().then(base=>{
      if(canvas.isConnected)canvas.getContext('2d')?.drawImage(base,0,0)
    }).catch(()=>{canvas.style.background="url('/krishimitra-logo.png') center/contain no-repeat"})
  },[])
  return <canvas className="farmer-art" width={1024} height={1536} ref={ref} aria-hidden="true"/>
}
