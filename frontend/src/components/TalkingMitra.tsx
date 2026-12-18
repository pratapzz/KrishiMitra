import {farmerArt} from './farmerArt'
import {useRef,useEffect} from 'react'

export function TalkingMitra({speaking,player}:{speaking:boolean,player:React.RefObject<(()=>number)|null>}){
 const root=useRef<SVGSVGElement>(null)
 const playing=useRef(false)
 useEffect(()=>{playing.current=speaking},[speaking])
 useEffect(()=>{
 const host=root.current!
 const $=(id:string)=>host.querySelector<SVGElement|HTMLCanvasElement>('#'+id)!
 const reduced=matchMedia('(prefers-reduced-motion:reduce)')
 const art=$('art') as HTMLCanvasElement,pen=art.getContext('2d')!
 let artwork:HTMLCanvasElement|undefined,pose=0,last=0
 let active=true
 void farmerArt().then(base=>{
   if(!active)return
   artwork=base
   pen.drawImage(base,0,0)
 }).catch(()=>{host.style.visibility='hidden'})
function mouth(v:number){
 // Retain the original illustrated smile. Animate only the space below the teeth.
 const f=Math.min(1,v*1.2)
 $('lip').setAttribute('d',`M466 244 Q488 251 514 242 Q491 ${251+f*20} 466 244`)
 $('lip').style.opacity=String(f)
 $('tongue').setAttribute('d',`M483 ${249+f*6} Q491 ${246+f*6} 501 ${248+f*6} Q491 ${253+f*8} 483 ${249+f*6}`)
 $('tongue').style.opacity=String(f*f)
}
function poseAt(t:number,reading:boolean,delta:number){
 if(!artwork||reduced.matches)return
 pose+=(Number(reading)-pose)*(1-Math.exp(-delta/220))
 if(!reading&&pose<.01)pose=0
 // Weight transfer around planted feet. Loose folds trail the body; the
 // bundle flexes progressively from the grip, strongest at the leaf tips.
 const sway=pose*10*Math.sin(3*t),lift=pose*5*Math.sin(4.8*t),bend=pose*16*Math.sin(4*t-.5)
 $('face').setAttribute('transform',`translate(${sway},${lift})`)
 pen.clearRect(0,0,1024,1536)
 if(!pose){pen.drawImage(artwork,0,0);return}
 const dx=(x:number,y:number)=>sway*Math.min(1,Math.max(0,(1390-y)/1020))+
   bend*Math.max(0,Math.min(1,(x-638)/150))*Math.max(0,(558-y)/335)**2+
   pose*Math.sin(t*4.2-y*.009)*5*Math.exp(-(((y-860)/150)**2))+
   pose*Math.sin(t*3.1-y*.014)*3*Math.exp(-(((y-1120)/130)**2))
 const dy=(y:number)=>lift*Math.min(1,Math.max(0,(1380-y)/1050))
 for(let y=0;y<1536;y+=24){
  const y1=y+dy(y),y2=y+24+dy(y+24)
  for(const [a,b] of [[0,638],[638,788],[788,1024]]){
   const x=a+dx(a,y),x2=b+dx(b,y)
   pen.drawImage(artwork,a,y,b-a,24,x,y1,x2-x+.3,y2-y1+.45)
  }
 }
}

 let frame=0
 function animate(ms:number){
  const reading=playing.current
  if(!reduced.matches && ms-last>=1000/30 && (reading||pose)){
    const delta=Math.min(ms-last,65)
    poseAt(ms/1000,reading,delta)
    const clock=ms
    mouth(reading?(player.current?.()??Math.abs(Math.sin(clock*.016)*Math.cos(clock*.006))):0)
    last=ms-((ms-last)%(1000/30))
  }
  frame=requestAnimationFrame(animate)
 }
 const gaze=setInterval(()=>{if(!reduced.matches)$('pupils').setAttribute('transform','translate('+(Math.random()*7-3)+' 0)')},1850)
 frame=requestAnimationFrame(animate)
 return ()=>{active=false;clearInterval(gaze);cancelAnimationFrame(frame)}
 },[player])
 return (<svg ref={root} id="portrait" viewBox="0 0 1024 1536" role="img" aria-label="Mitra">
<foreignObject width="1024" height="1536"><canvas id="art" width="1024" height="1536"></canvas></foreignObject>
<g id="face">
<g transform="rotate(-17 473 181)">
<path fill="#ce7138" d="M396 185Q422 138 454 180Q433 214 396 185M489 181Q515 139 548 180Q519 204 489 181"/>
<g id="eyes"><path fill="#fff4d6" d="M399 184Q423 155 451 181Q428 199 399 184M492 180Q516 153 545 180Q522 195 492 180"/>
<g id="pupils" fill="#271a18"><circle cx="427" cy="179" r="11"/><circle cx="519" cy="176" r="11"/><g fill="white"><circle cx="430" cy="175" r="3"/><circle cx="522" cy="172" r="3"/></g></g>
<path d="M398 184Q422 154 452 181M491 180Q515 152 546 180" stroke="#36221b" fill="none" strokeWidth="5"/>
</g></g>
<g transform="rotate(-17 490 240)"><path id="lip" fill="#53231d"/><path id="tongue" fill="#ae4a40"/></g>
<circle id="origin" cx="489" cy="243" r="1" opacity="0"/></g>
</svg>
)
}
