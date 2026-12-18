// Share the approved portrait and its paper fade across the app.
let cached: Promise<HTMLCanvasElement> | undefined
export function farmerArt() {
  if (!cached) cached = new Promise<HTMLCanvasElement>((resolve,reject)=>{
    const farmer=new Image()
    farmer.onerror=()=>{cached=undefined;reject(new Error('Portrait unavailable'))}
    farmer.onload=()=>{
      const art=document.createElement('canvas')
      art.width=1024
      art.height=1536
      const pen=art.getContext('2d')!
      pen.drawImage(farmer,0,0)
      // Make the warm paper fade smoothly into the common background.
      const frame=pen.getImageData(0,0,1024,1536), pixels=frame.data
      for(let n=0;n<pixels.length;n+=4){
        const r=pixels[n],g=pixels[n+1],b=pixels[n+2]
        if(r>221&&g>210&&b>182&&r>=b){
         const f=Math.min(1,(r-221)/22,(g-210)/23,(b-182)/27)
         pixels[n+3]=Math.round(255*(1-f))
        }
      }
      pen.putImageData(frame,0,0)
      resolve(art)
    }
    farmer.src='/mitra/farmer.png'
  })
  return cached
}
