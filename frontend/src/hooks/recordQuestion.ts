// Decode the browser's recorder format locally and send only mono 16 kHz WAV.
async function wav(blob:Blob){
  const ctx=new OfflineAudioContext(1,1,16000)
  const samples=(await ctx.decodeAudioData(await blob.arrayBuffer())).getChannelData(0)
  if(samples.length<2400 || !samples.some(n=>Math.abs(n)>.004)) throw Error('silent')
  const bytes=new Uint8Array(44+samples.length*2)
  const view=new DataView(bytes.buffer)
  const tag=(offset:number,text:string)=>bytes.set(new TextEncoder().encode(text),offset)
  const u32=(offset:number,value:number)=>view.setUint32(offset,value,true)
  tag(0,'RIFF');u32(4,bytes.length-8);tag(8,'WAVEfmt ');u32(16,16)
  view.setUint16(20,1,true);view.setUint16(22,1,true)
  u32(24,16000);u32(28,32000);view.setUint16(32,2,true);view.setUint16(34,16,true)
  tag(36,'data');u32(40,bytes.length-44)
  samples.forEach((n,i)=>view.setInt16(44+i*2,Math.max(-1,Math.min(1,n))*32767,true))
  let binary=''
  for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192))
  return btoa(binary)
}

export function recordQuestion(send:(audio:string)=>void,fail:(reason?:string)=>void){
  let cancelled=false,finish:(()=>void)|undefined
  const control={stop:()=>{if(finish)finish();else{cancelled=true;fail()}},cancel:()=>{cancelled=true;finish?.()}}
  void navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true}}).then(stream=>{
    const close=()=>stream.getTracks().forEach(track=>track.stop())
    if(cancelled){close();return}
    try{
      const recorder=new MediaRecorder(stream)
      const parts:Blob[]=[]
      recorder.ondataavailable=e=>parts.push(e.data)
      finish=()=>{if(recorder.state!=='inactive')recorder.stop();close()}
      recorder.onerror=()=>{control.cancel();fail()}
      recorder.onstop=async()=>{
        clearTimeout(timer);close()
        if(cancelled)return
        try{
          const data=await wav(new Blob(parts,{type:recorder.mimeType}))
          if(!cancelled)send(data)
        }catch(e){if(!cancelled)fail(e instanceof Error?e.message:undefined)}
      }
      recorder.start()
      const timer=setTimeout(control.stop,20000)
    }catch{close();throw Error('recording')}
  }).catch(()=>{if(!cancelled)fail()})
  return control
}
