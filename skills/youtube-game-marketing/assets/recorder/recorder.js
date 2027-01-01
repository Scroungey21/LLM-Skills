'use strict';
const $=id=>document.getElementById(id), token=document.querySelector('meta[name=session]').content;
const formFields=['channel','game','edition','episode','title','language','mode','intention','nuance','goal'];
const names={original:'Natural',clean:'Cleaned',lower:'Slightly lower',higher:'Slightly higher'};
let statusInfo={},choices=[],pick=null,brief=null,take=null,profile='',review='',revision='',prev='',draft='',writing=false;
let capture=null,ws=null,busy=false,currentURL='',frames=0,seq=0,poll=null,polling=false,handling=false;
const slug=t=>t.replace(/[^a-zA-Z0-9_-]/g,'-');
function show(k,b=true){$(k).hidden=!b}
function txt(k,t){$(k).textContent=t||''}
function el(k,t,cls){const e=document.createElement(k);e.textContent=t||'';if(cls)e.className=cls;return e}
function warn(e){txt('notice',e?(e.message||String(e)):'');show('notice',!!e)}
async function call(name,body,blob=false){
 const opts={headers:{'X-Studio':token}};
 if(body){opts.method='POST';opts.headers['Content-Type']='application/json';opts.body=JSON.stringify(body)}
 const r=await fetch('/api/'+name,opts);
 if(!r.ok){const error=await r.text();let msg;try{msg=JSON.parse(error).error}catch{}
 throw Error(msg||'The local recorder could not complete this step. Check the server, then reopen the take.')}
 return blob?r.blob():r.json()
}
function act(fn){return async()=>{warn('');try{await fn()}catch(err){warn(err)}}}
function time(s){return [Math.floor(s/60),Math.floor(s%60)].map(x=>String(x).padStart(2,'0')).join(':')}
function clearReview(){
 clearInterval(poll);review='';revision='';$('share').checked=$('agree').checked=false;
 for(const id of ['decision','approval','receipt','apply'])show(id,false)
}
function setText(v){prev=$('words').value;$('words').value=v;writing=true;clearReview()}
let titleEdited=false;
$('title').oninput=()=>{titleEdited=!!$('title').value.trim()};
function choose(x,i){
 pick=x;document.querySelectorAll('.card').forEach((q,j)=>{q.classList.toggle('active',j===i);q.querySelector('button').setAttribute('aria-pressed',String(i===j))});
 if(i>=0)$('custom').value='';
 if(!pick){show('questions',false);return}
 if(!titleEdited)$('title').value=x.theme.slice(0,200);
 txt('questionA',x.q1||'What should a player be able to do or feel?');
 txt('questionB',x.q2||'How would you explain that, and what would be easy to get wrong?');
 show('questions')
}
function selectProject(){
 if(busy)return;
 titleEdited=false;
 const p=choices[Number($('preset').value)]||{};
 for(let k of formFields){if(!['language','mode','goal'].includes(k))$(k).value=p[k]||''}
 $('identity').open=!p.game;
 txt('context',p.history||'Choose a stable video ID to keep later takes together.');
 txt('evidence',p.reason||'Choose your own subject, then add the player experience and the nuance you want to keep.');
 $('cards').replaceChildren();
 (p.themes||[]).forEach((x,i)=>{
  const card=el('article','','card'),btn=el('button','Choose '+String.fromCharCode(65+i));
  card.append(el('p',String.fromCharCode(65+i)+'   /   Suggested subject','idx'),el('h2',x.theme),el('p',x.why),el('blockquote',x.script),btn);
  btn.onclick=()=>choose(x,i);$('cards').append(card)
 });
 $('custom').value='';choose(null,-1);show('choose');show('desk',false);clearReview();
}
function panel(b,script){
 clearReview();brief=b;take=null;profile='';draft='';writing=false;frames=0;
 txt('linked',b.game+'   /   '+b.episode);txt('subject',b.theme);
 txt('hint',b.intention||b.angle||'Explain what the player does, why you wanted it, and one thing you actually built.');
 txt('sample',script||'');show('draftbox',!!script);$('draftbox').open=false;
 $('words').value='';prev='';$('notes').value='';$('visual').value='';
 txt('sync','Editable at any time');txt('live','Live words will appear here. Check names and technical terms after stopping.');
 show('desk');show('choose',false);show('review',false);reset('Ready when you are');
 for(const id of formFields)$(id).disabled=true;
 $('identity').open=false;$('preset').disabled=true;
 $('desk').scrollIntoView({block:'start'})
}
function newBrief(){
 let b=Object.fromEntries(formFields.map(k=>[k,$(k).value.trim()]));
 if(!pick||!b.channel||!b.game||!b.title||!/^[a-z0-9][a-z0-9_-]{0,59}$/i.test(b.episode)){
  $('identity').open=true;throw Error('Choose a channel, game, short video ID and topic in the channel details.')}
 b.theme=pick.theme;b.angle=pick.why||'';panel(b,pick.script)
}
function buttons(){
 const allowed=statusInfo.asr==='ready'||($('manual').checked&&statusInfo.asr==='unavailable');
 $('record').disabled=$('pick').disabled=busy||!allowed;
 $('change').disabled=$('reread').disabled=busy;
 $('stop').disabled=!(busy&&capture&&capture.node);
 for(const b of $('takes').querySelectorAll('button'))b.disabled=busy;
 $('manual').disabled=busy;
 $('use').disabled=!draft;$('undo').disabled=!prev;
}
function reset(t){
 busy=false;txt('state',t||'Ready when you are');buttons();txt('clock',time(frames/48000));waveform(new Int16Array(480))
}
function waveform(data){
 let c=$('meter'),ctx=c.getContext('2d'),w=c.width,h=c.height;ctx.clearRect(0,0,w,h);let peak=0;
 for(let i=0;i<w;i+=6){
  let j=Math.floor(i*data.length/w),z=Math.ceil((i+6)*data.length/w),v=0;
  for(let a=j;a<Math.min(z,data.length);a++)v=Math.max(v,Math.abs(data[a]));
  peak=Math.max(v,peak);let len=Math.max(2,Math.min(h-3,Math.sqrt(v/32768)*h));ctx.fillStyle=v>=32650?'#bd3822':'#267667';ctx.fillRect(i,h/2-len/2,3.5,len)
 }
 txt('level',!peak?'':peak>=32650?'Clipping · move back':Math.round(20*Math.log10(peak/32768))+' dBFS')
}
async function init(){
 statusInfo=await call('status');let ready=statusInfo.asr==='ready';
 txt('model',ready?'On-device transcript ready':statusInfo.asr==='loading'?'Loading local speech model…':'Speech model unavailable');
 $('led').classList.toggle('on',ready);show('manualbox',statusInfo.asr==='unavailable');
 if(statusInfo.warning)warn(statusInfo.warning);
 if(!$('preset').options.length){
  choices=statusInfo.projects;
  choices.forEach((x,i)=>$('preset').add(new Option(x.game+' · '+x.edition,String(i))));
  $('preset').add(new Option('New game or channel',String(choices.length)));
  selectProject();await historyList()
 }
 buttons();if(statusInfo.asr==='loading')setTimeout(act(init),1200)
}
async function historyList(){
 const items=await call('takes');$('takes').replaceChildren();show('empty',items.length===0);
 for(let m of items){const b=el('button',m.brief.title,'take');b.append(el('small',m.brief.game+' / '+m.brief.episode+' · '+time(m.audio.seconds)+' · '+new Date(m.created).toLocaleString()));
 b.onclick=act(async()=>{if(busy)return;
 const pi=choices.findIndex(p=>p.channel===m.brief.channel&&p.game===m.brief.game&&p.edition===m.brief.edition);
 $('preset').value=String(pi<0?choices.length:pi);selectProject();
 const opts=choices[pi]?.themes||[],idx=opts.findIndex(t=>t.theme===m.brief.theme);
 if(idx<0)$('custom').value=m.brief.theme||'';
 choose(opts[idx]||{theme:m.brief.theme||m.brief.title,why:m.brief.angle},idx);
 for(const id of formFields)$(id).value=m.brief[id]||'';
 titleEdited=m.brief.title!==m.brief.theme;
 txt('context',m.brief.channel+' / '+m.brief.edition);
 panel(m.brief,opts[idx]?.script||'');await finish(m,true)});$('takes').append(b)}
}
async function release(){
 let c=capture;capture=null;if(!c)return;
 c.stream?.getTracks().forEach(t=>t.stop());c.node?.disconnect();c.source?.disconnect();await c.context?.close().catch(()=>{})
}
async function fault(msg){
 await release();if(ws&&ws.readyState===1)ws.close();ws=null;reset('Stopped');warn(msg)
}
function liveText(text,through){
 draft=text;txt('live',text||'Listening…');txt('sync',writing?'Typing protected · live text below':'Live draft · '+time(through));
 if(!writing){$('words').value=text;$('words').scrollTop=$('words').scrollHeight}
 buttons()
}
async function start(file){
 if(!brief||busy)return;
 $('audio').pause();clearReview();show('review',false);frames=0;draft='';writing=!!$('words').value.trim();
 busy=true;buttons();txt('clock','00:00');txt('state',file?'Reading local audio…':'Waiting for the microphone…');
 txt('live',file?'Preparing local transcript…':'Listening for speech…');$('livebox').open=true;
 txt('sync',writing?'Your reading copy stays here':'Live draft');
 try{
  let arr;
  if(file){
    if(file.size>360*1024*1024)throw Error('Choose a smaller audio file.');
    const temp=new AudioContext({sampleRate:48000});
    try{const decoded=await temp.decodeAudioData(await file.arrayBuffer());
      if(decoded.duration>statusInfo.limit)throw Error('Use a recording of 30 minutes or less.');
      arr=new Int16Array(decoded.length);
      const channels=[];for(let i=0;i<decoded.numberOfChannels;i++)channels.push(decoded.getChannelData(i));
      for(let i=0;i<arr.length;i++){
        let sum=0;for(let ch of channels)sum+=ch[i];arr[i]=Math.round(Math.max(-1,Math.min(1,sum/channels.length))*32767)
      }
    }finally{await temp.close()}
  }else{
    if(!navigator.mediaDevices?.getUserMedia)throw Error('Microphone access requires the local recorder in a compatible browser. Import also works.');
    capture={context:new AudioContext({sampleRate:48000})};
    await capture.context.resume();
    capture.stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:false,noiseSuppression:false,autoGainControl:false},video:false});
    await capture.context.audioWorklet.addModule('capture.js');
    capture.source=capture.context.createMediaStreamSource(capture.stream)
  }
  let sock=ws=new WebSocket('ws://'+location.host+'/record');
  sock.onopen=()=>sock.send(JSON.stringify({session:token,brief,import:!!file,audioOnly:!!$('manual').checked}));
  sock.onmessage=async e=>{
   if(ws!==sock)return;
   try{
    const m=JSON.parse(e.data);
    if(m.error)throw Error(m.error);
    if(m.warn)warn(m.warn);
    if(m.ready){
     if(file){
      txt('state','Saving this local recording…');
      for(let i=0;i<arr.length;i+=48000){
       while(sock.bufferedAmount>4000000&&sock.readyState===1)await new Promise(r=>setTimeout(r,25));
       if(sock.readyState!==1)return;
       sock.send(arr.slice(i,i+48000));
      }
      frames=arr.length;sock.send('finish')
     }else{
      let c=capture;c.node=new AudioWorkletNode(c.context,'developer-pcm');
      c.node.port.onmessage=async event=>{
       if(ws!==sock)return;
       if(event.data==='done'){
        await release();if(sock.readyState===1)sock.send('finish');buttons();return
       }
       if(sock.readyState!==1)return;
       const a=new Int16Array(event.data);sock.send(a);frames+=a.length;waveform(a);txt('clock',time(frames/48000));
       if(frames>=(statusInfo.limit-1)*48000)stop()
      };
      c.stream.getAudioTracks()[0].onended=()=>stop();
      const silent=c.context.createGain();silent.gain.value=0;
      c.source.connect(c.node).connect(silent).connect(c.context.destination);
      txt('state','● Recording');buttons()
     }
    }
    if('draft' in m)liveText(m.draft,m.through);
    if(m.processing){txt('state','Audio saved · checking transcript…');txt('clock',time(m.seconds))}
    if(m.complete){ws=null;await release();await finish(m.complete,false);await historyList()}
   }catch(err){await fault(err)}
  };
  sock.onclose=()=>{if(ws===sock&&busy)fault('The connection stopped. Check Saved takes before recording again.')};
  sock.onerror=()=>fault('Could not reach the local recorder.')
 }catch(err){await fault(err.name==='NotAllowedError'?'Microphone access was declined. You can import an audio file or allow the mic in your browser.':err)}
}
function stop(){
 if(!capture?.node||capture.stopping)return;
 capture.stopping=true;txt('state','Finishing the take…');$('stop').disabled=true;
 capture.node.port.postMessage('flush')
}
async function audition(kind){
 const n=++seq;
 const ply=$('audio'),at=ply.ended?0:ply.currentTime,go=!ply.paused;ply.pause();
 clearReview();profile='';$('ask').disabled=true;
 for(const btn of $('profiles').children)btn.setAttribute('aria-pressed','false');
 txt('stats','Loading '+names[kind]+'…');
 const blob=await call('audio/'+take.take+'/'+kind,null,true);
 if(n!==seq)return;
 if(currentURL)URL.revokeObjectURL(currentURL);currentURL=URL.createObjectURL(blob);profile=kind;
 for(const btn of $('profiles').children)btn.setAttribute('aria-pressed',String(btn.dataset.voice===kind));
 ply.onloadedmetadata=()=>{ply.currentTime=Math.min(at||0,ply.duration||0);if(go)ply.play().catch(()=>{})};
 ply.src=currentURL;ply.load();$('ask').disabled=false;
 const a=take.audio;
 txt('stats',time(a.seconds)+' · source peak '+a.peak_dbfs+' dBFS · '+(a.near_clip_samples?'Possible clipping. Listen for distortion.':a.rms_dbfs<-43?'Quiet input. Check the gain.':'Check the phrasing against the audio.'))
}
async function finish(m,reopen){
 take=m;draft=m.transcript;frames=m.audio.samples;
 txt('draftResult','');txt('live',draft||'No reliable words detected. Listen to the recording and enter the text manually.');
 if(!writing||reopen)$('words').value=draft;
 txt('sync',writing?'Your text was kept. Compare it below.':'Local transcript · check names and claims');
 if(m.error)warn(m.error);
 reset(m.state==='interrupted'?'Interrupted · verify the ending':'Take saved locally');
 show('review');$('profiles').replaceChildren();$('audio').removeAttribute('src');$('audio').load();
 for(const k of statusInfo.profiles){let b=el('button',names[k]);b.dataset.voice=k;b.onclick=act(()=>audition(k));$('profiles').append(b)}
 putFlags(m.flags);let saved=null;
 if(reopen&&m.review){try{saved=await call('decision/'+m.review)}catch{}}
 await audition(saved?.candidate.profile||m.draft?.profile||'original');
 if(reopen&&m.draft&&!saved){$('words').value=m.draft.transcript;$('notes').value=m.draft.notes;$('visual').value=m.draft.visual;txt('sync','Local draft restored · audio unchanged')}
 if(saved){$('words').value=saved.candidate.transcript;$('notes').value=saved.candidate.notes;$('visual').value=saved.candidate.visual;watch(saved)}
}
function putFlags(flags=[]){
 $('flags').replaceChildren(el('b','Listening checklist'),el('p','Check names, facts and anything you want kept private. These local hints can miss issues.'));
 if(/\bminer\b/i.test(brief?.game||'')&&/\bminors?\b/i.test($('words').value))
  $('flags').append(el('p','Listen again to “minor.” Did you say “miner”? Check the recording before changing the text.'));
 for(const s of flags)$('flags').append(el('p',s))
}
function payload(){
 if(!profile||!take)throw Error('Select an audition first.');
 if(!$('visual').value)throw Error('Choose a picture treatment first.');
 return {profile,visual:$('visual').value,transcript:$('words').value,notes:$('notes').value,share:$('share').checked}
}
function displayReview(r){
 if(review!==r.key)return;
 show('decision');txt('reference',review);putFlags(r.flags);
 if(!r.response){txt('instructions','Tell your editor in this chat that review '+review+' is ready. This page reads the local reply when it arrives. No message is sent automatically.');return}
 clearInterval(poll);
 const a=r.response,yes=a.decision==='agree';txt('instructions',yes?'Editor checked this exact version. You have the final say.':'The editor has suggestions. You decide which ones to keep.');
 txt('reply',[a.summary,...a.observations,a.suggested_text].filter(Boolean).join('\n\n'));
 show('apply',!yes&&!!a.suggested_text);$('apply').onclick=()=>setText(a.suggested_text);
 show('approval',yes)
}
function watch(r){
 clearReview();review=r.key;txt('reply','');displayReview(r);
 if(!r.response)poll=setInterval(async()=>{
  if(polling||!review)return;polling=true;
  try{displayReview(await call('decision/'+review))}catch(e){warn(e)}finally{polling=false}
 },4500)
}
$('saveDraft').onclick=act(async()=>{
 if(!take||!profile)return;
 await call('draft/'+take.take,{profile,visual:$('visual').value,transcript:$('words').value,notes:$('notes').value});
 clearReview();txt('sync','Draft saved locally · recording unchanged');txt('draftResult','Draft saved. Request a fresh review when ready.')
});
$('ask').onclick=act(async()=>{
 const b=payload();if(!b.share)throw Error('Listen and check the review box first.');
 const chosen=take.take;$('ask').disabled=true;
 try{const response=await call('ask/'+chosen,b);
 if(chosen===take?.take&&JSON.stringify(payload())===JSON.stringify(b))watch(response)
 }finally{$('ask').disabled=false}
});
$('commit').onclick=act(async()=>{
 if(!$('agree').checked||!review)throw Error('Review and approve this exact take first.');
 $('commit').disabled=true;
 try{const r=await call('select/'+take.take,{...payload(),approved:true,review});
  revision=r.revision;show('receipt');txt('saved','Your private edit package is ready. Tell the editor the take ID '+r.take+'. Saved in '+r.path);
  show('approval',false)
 }finally{$('commit').disabled=false}
});
$('download').onclick=act(async()=>{
 const zip=await call('zip/'+revision,null,true);const a=el('a');a.href=URL.createObjectURL(zip);a.download='Editor-'+slug(brief.episode)+'-'+revision+'.zip';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)
});
$('copyref').onclick=act(()=>navigator.clipboard.writeText(review));
$('record').onclick=act(()=>start(null));$('stop').onclick=stop;$('pick').onclick=()=>$('file').click();
$('file').onchange=act(async()=>{let f=$('file').files[0];$('file').value='';if(f)await start(f)});
$('preset').onchange=selectProject;$('custom').oninput=()=>choose($('custom').value.trim()?{theme:$('custom').value.trim()}:null,-1);
$('proceed').onclick=act(newBrief);$('manual').onchange=buttons;
$('change').onclick=()=>{clearReview();$('audio').pause();$('preset').disabled=false;for(let k of formFields)$(k).disabled=false;if(Number($('preset').value)===choices.length)$('identity').open=true;show('desk',false);show('choose');$('choose').scrollIntoView()};
$('words').oninput=()=>{writing=true;clearReview();txt('sync',busy?'Typing protected · live words below':'Text edited · recording unchanged')};
$('visual').onchange=clearReview;$('notes').oninput=clearReview;
$('use').onclick=()=>{if(draft){setText(draft);buttons()}};
$('undo').onclick=()=>{if(prev){setText(prev);buttons()}};
$('load').onclick=()=>{setText($('sample').textContent);buttons()};
$('reread').onclick=()=>{if(!busy){clearReview();$('audio').pause();txt('sample',$('words').value);show('draftbox');$('draftbox').open=true;
 $('words').value='';writing=false;draft='';show('review',false);txt('live','Your previous recording remains in Saved takes. Press Record when ready.');txt('state','Ready for a new take');buttons();$('record').scrollIntoView({block:'center'})}};
window.addEventListener('beforeunload',e=>{if(busy){e.preventDefault();e.returnValue=''}});
act(init)();
