import {FarmerPortrait} from '../components/FarmerPortrait'
import type { ReactNode } from 'react'

type Scene = 'farm' | 'crops' | 'guide' | 'budget' | 'leaf' | 'cloud' | 'mitra' | 'profile'

export function MeadowTitle({scene,title,subtitle,children}:{
  scene:Scene
  title:string
  subtitle?:string
  children?:ReactNode
}) {
  const portrait = scene === 'mitra' || scene === 'profile'
  return <section className="meadow-title" data-scene={scene}>
    <div>
      <h2>{title}</h2>
      {subtitle && <p>{subtitle}</p>}
      {children}
    </div>
    <div className="meadow-picture" aria-hidden="true">
      {portrait?<FarmerPortrait/>:<img src={'/meadow/'+scene+'.svg'} alt=""/>}
      {portrait && <span className="material-symbols-outlined">{scene==='mitra'?'forum':'settings'}</span>}
    </div>
  </section>
}
