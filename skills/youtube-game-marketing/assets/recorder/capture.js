class PCMInput extends AudioWorkletProcessor {
  constructor(){super();this.pending=new Int16Array(4800);this.pos=0;this.active=true;
    this.port.onmessage=e=>{if(e.data==='flush'){this.active=false;this.emit();this.port.postMessage('done')}}}
  emit(){if(!this.pos)return;let x=this.pending.slice(0,this.pos);this.port.postMessage(x.buffer,[x.buffer]);this.pos=0}
  process(inputs){let x=inputs[0]?.[0];if(!this.active)return false;
    if(x)for(let v of x){this.pending[this.pos++]=Math.round(Math.max(-1,Math.min(1,v))*32767);if(this.pos===4800)this.emit()}
    return true}
}
registerProcessor('developer-pcm',PCMInput)
