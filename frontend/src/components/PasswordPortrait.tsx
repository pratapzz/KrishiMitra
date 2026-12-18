import {useEffect,useRef} from 'react'
import {farmerArt} from './farmerArt'

// The portrait only receives a visibility flag, never password text.
export function PasswordPortrait({covered}:{covered:boolean}) {
  const ref=useRef<HTMLCanvasElement>(null)
  const progress=useRef(0)
  useEffect(()=>{
    const canvas=ref.current!
    const ctx=canvas.getContext('2d')
    if(!ctx)return
    let active=true
    let frame=0
    const target=covered?1:0
    const reduce=matchMedia('(prefers-reduced-motion:reduce)')
    void farmerArt().then(base=>{
      if(!active)return
      let last=performance.now()
      function tick(now:number){
        if(!active||!ctx)return
        const diff=target-progress.current
        const delta=Math.max(0,Math.min(40,now-last))/625
        progress.current=reduce.matches||Math.abs(diff)<=delta?target:progress.current+Math.sign(diff)*delta
        last=now
        const t=progress.current
        paint(ctx,base,t*t*(3-2*t))
        if(t!==target)frame=requestAnimationFrame(tick)
      }
      tick(last)
    }).catch(()=>{canvas.style.background="url('/krishimitra-logo.png') center/contain no-repeat"})
    return ()=>{active=false;cancelAnimationFrame(frame)}
  },[covered])
  return <canvas ref={ref} className="farmer-art password-art" width={1024} height={1070} aria-hidden="true"/>
}

const path=(d:string)=>new Path2D(d)
// Keep the original rolled cuff and hinge the elbow inside its opening.
const arm=path('M0 222H201V345Q215 421 236 460Q278 524 210 566L184 574Q133 535 138 466L131 381Q50 357 0 307Z')
function paint(ctx:CanvasRenderingContext2D,base:HTMLCanvasElement,t:number){
 ctx.clearRect(0,0,1024,1070)
 if(t===0){ctx.drawImage(base,0,0);return}
 ctx.save()
 const rest=path('M0 0H1024V1070H0Z');rest.addPath(arm)
 ctx.clip(rest,'evenodd');ctx.drawImage(base,0,0);ctx.restore()
 // Inner sleeve, visible only as a narrow seam behind the elbow.
 ctx.fillStyle='#163c3a'
 ctx.fill(path('M149 521Q148 478 224 448C272 468 259 549 193 574Q163 567 149 521Z'))
 const blend=(a:number,b:number)=>a+(b-a)*t
 const x=blend(164,365)-20*Math.sin(Math.PI*t)
 const y=blend(353,218)-48*Math.sin(Math.PI*t)
 const bend=-1.72+1.40*t
 const turn=Math.max(0,Math.min(1,(t-.24)/.5))
 const roll=turn*turn*(3-2*turn)
 const size=(.84+.16*t)*Math.min(1,Math.max(.15,(turn-.30)/.24))
 const thickness=size*(.34+.66*Math.abs(Math.cos(Math.PI*turn)))
 const hand=new DOMMatrix().translate(x,y).rotate(bend*180/Math.PI).scale(size,thickness)
 const point=(u:number,v:number)=>hand.transformPoint({x:u,y:v})
 // Trace one uninterrupted outline from the sleeve around the fingers and back.
 const a=point(17,-52)
 if(turn>.30){
   // Work in wrist coordinates to keep the forearm and hand on a single contour.
   const outline=new Path2D()
   const inv=hand.inverse()
   const local=(u:number,v:number)=>inv.transformPoint({x:u,y:v})
   const p=local(x-32,y+18),q=local(x-19,y-8),r=local(a.x-14,a.y+16)
   const end=local(x+23,y+46),support=local(x+34,y+30)
   const start=local(151,520),c1=local(132,blend(469,443)),c2=local(blend(150,230),blend(405,368))
   const coords=(o:DOMPoint)=>o.x+' '+o.y
   const f='Q34 -69 69 -68 L96 -67 Q112 -66 108 -55 Q107 -50 90 -48 L75 -44 L161 -43 C180 -42 181 -25 164 -22 L100 -20 L185 -19 C205 -18 205 1 187 3 L101 4 L175 5 C193 7 191 25 175 27 L96 26 L149 29 C167 31 164 49 148 49 L68 48'
   const c3=local(blend(211,323),blend(415,339)),c4=local(blend(238,264),blend(439,424))
   const back=new Path2D('M'+coords(start)+' C'+[c1,c2,p,q,r].map(coords).join(' ')+' 17 -52 '+f+
    ' Q'+coords(support)+' '+coords(end)+' C'+[c3,c4,local(251,492)].map(coords).join(' ')+
    ' C'+[local(254,530),local(219,564),local(189,568)].map(coords).join(' ')+
    ' Q'+coords(local(160,556))+' '+coords(start)+' Z')
   outline.addPath(back,hand)
   shade(outline)
 }
 if(turn<=.30){
   const limb=new Path2D()
   limb.moveTo(151,520)
   limb.bezierCurveTo(132,blend(469,443),blend(150,230),blend(405,368),x-32,y+18)

   limb.lineTo(x+32,y-10)
   limb.bezierCurveTo(x+37,y+45,245,449,251,492)
   limb.bezierCurveTo(254,530,219,564,189,568)
   limb.quadraticCurveTo(160,556,151,520)
   shade(limb)
 }
 if(turn<.70){
   ctx.save();ctx.translate(x,y)
   const fade=Math.min(1,Math.max(0,(turn-.30)/.40))
   ctx.globalAlpha=1-fade*fade*(3-2*fade)
   ctx.rotate(2.61*Math.min(1,t*1.14))
   ctx.scale(1-.36*roll,1-.59*roll)
   ctx.translate(-164,-353)
   ctx.clip(path('M0 220H205V334L192 348L200 378Q166 392 133 376Q40 352 0 307Z'))
   ctx.drawImage(base,0,0);ctx.restore()
 }
 if(turn<=.30)return
 function shade(shape:Path2D){
   ctx.save()
   const skin=ctx.createLinearGradient(151,481,246,530)
   skin.addColorStop(0,'#ae5020');skin.addColorStop(.35,'#d77432');skin.addColorStop(.8,'#ed9148');skin.addColorStop(1,'#cd662a')
   ctx.fillStyle=skin;ctx.strokeStyle='#783514';ctx.lineWidth=3.6;ctx.lineJoin='round'
   ctx.shadowColor='#47281440';ctx.shadowBlur=6;ctx.shadowOffsetY=4
   ctx.fill(shape);ctx.shadowColor='transparent';ctx.stroke(shape);ctx.clip(shape)
   const light=ctx.createRadialGradient(x+75,y-28,0,x+75,y-28,190)
   light.addColorStop(0,'#ffb467');light.addColorStop(1,'#ec884000')
   ctx.fillStyle=light;ctx.fillRect(0,0,700,600)
   ctx.strokeStyle='#76300e52';ctx.lineWidth=1.9
   for(let i=0;i<38;i++){
     const f=i/52,u=181+((i*29)%34)+(x-208)*f,v=539+(y-536)*f
     ctx.beginPath();ctx.moveTo(u,v);ctx.quadraticCurveTo(u-4+9*t,v-8,u-5+15*t,v-17);ctx.stroke()
   }
   ctx.restore()
 }
 ctx.save();ctx.transform(hand.a,hand.b,hand.c,hand.d,hand.e,hand.f)
 ctx.globalAlpha=Math.max(0,Math.min(1,(turn-.45)/.3));ctx.lineCap='round';ctx.lineWidth=1.5;ctx.strokeStyle='#ac5128';ctx.fillStyle='#ffbc82'
 for(const [u,v] of [[161,-32],[185,-8],[174,16],[148,39]]){
   ctx.beginPath();ctx.ellipse(u,v,8,5,0,0,Math.PI*2);ctx.fill();ctx.stroke()
   ctx.beginPath();ctx.moveTo(u-27,v-6);ctx.quadraticCurveTo(u-23,v,u-27,v+5);ctx.stroke()
 }
 ctx.strokeStyle='#b7582b';ctx.lineWidth=2.4
 ctx.stroke(path('M74 -44Q57 -34 41 -29 M45 -8Q65 -15 90 -12 M46 17Q69 12 85 15 M17 29L28 22 M82 32L89 34'))
 ctx.restore()
}
