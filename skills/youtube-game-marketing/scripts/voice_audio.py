"""Local speech recognition and non-synthetic audition mixes."""
from pathlib import Path
import hashlib, json, math, os, shutil, subprocess, threading, wave
import numpy as np
from scipy.signal import resample_poly

RATE=48000
PROFILES=('original','clean','lower','higher')
HIDDEN={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {}

def digest(p):
    with Path(p).open('rb') as f:
        h=hashlib.sha256()
        for part in iter(lambda:f.read(1<<20),b''):h.update(part)
        return h.hexdigest()

def save(p,content):
    p=Path(p)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(content if isinstance(content,str) else json.dumps(content,ensure_ascii=False,indent=2),encoding='utf-8')
    tmp.replace(p)

def read(p):
    return json.loads(Path(p).read_text('utf8'))

def wav_info(p):
    with wave.open(str(p),'rb') as w:
        if (w.getnchannels(),w.getsampwidth(),w.getframerate())!=(1,2,RATE):
            raise ValueError('Expected mono PCM16 at 48 kHz')
        n=w.getnframes()
        total=clips=peak=0
        while True:
            data=w.readframes(48000)
            if not data:break
            a=np.frombuffer(data,dtype='<i2').astype(np.float64)
            total+=np.sum(a*a)
            peak=max(peak,np.max(abs(a)))
            clips+=int((abs(a)>=32760).sum())
    db=lambda x:round(20*math.log10(max(1,x)/32768.),1)
    return dict(samples=n,seconds=round(n/RATE,4),peak_dbfs=db(peak),
                rms_dbfs=db(math.sqrt(total/max(n,1))),near_clip_samples=clips)

def ff(args):
    result=subprocess.run(['ffmpeg','-hide_banner','-nostdin','-v','error',*map(str,args)],
                            capture_output=True, **HIDDEN)
    if result.returncode:
        raise ValueError('FFmpeg could not create this preview. The original is safe.')
    return result

def profiles():
    return list(PROFILES if shutil.which('ffmpeg') else PROFILES[:1])

def render(src,kind):
    """The original is immutable. No voice generation and no duration changes."""
    src=Path(src)
    if kind not in PROFILES:raise ValueError('Unknown audio option')
    if kind=='original':return src
    out=src.parent/(kind+'.wav')
    if out.exists():return out
    stats=wav_info(src)
    n=stats['samples']
    if n<1:raise ValueError('No recorded samples')
    if stats['peak_dbfs']<-65:raise ValueError('No usable voice signal in this recording.')
    # Gentle denoising is a listening option. Never overwrite the source.
    chain=['highpass=f=72:p=2','afftdn=nr=6:nf=-48:tn=1:gs=5']
    if kind in ('higher','lower'):
        # A small resampling move with overlap-add tempo compensation avoids
        # the phasey sound of a long-window phase vocoder on spoken consonants.
        factor=1.07 if kind=='higher' else .93
        chain+=['asetrate='+str(round(RATE*factor)),'aresample=48000','atempo='+str(1/factor)]
        chain+=['equalizer=f=310:t=q:w=1.2:g=1.4','equalizer=f=2100:t=q:w=1.2:g=-0.8'] if kind=='higher' else [
            'equalizer=f=260:t=q:w=1.2:g=-1.6','equalizer=f=2400:t=q:w=1.2:g=0.8']
    raise_db=max(-12,min(12,-21-stats['rms_dbfs']))
    chain+=['volume=%.2fdB'%raise_db,'acompressor=threshold=0.17:ratio=2.0:attack=14:release=155:makeup=1.35',
            'alimiter=limit=0.78:attack=4:release=90:level=0:latency=1',
            'apad=whole_len='+str(n),'atrim=end_sample='+str(n)]
    tmp=out.with_suffix('.part.wav')
    ff(['-y','-i',src,'-af',','.join(chain),'-map_metadata','-1','-ar',RATE,'-ac',1,'-c:a','pcm_s16le',tmp])
    if wav_info(tmp)['samples']!=n:raise ValueError('Preview length changed. Please use Original.')
    tmp.replace(out)
    return out

class Recognizer:
    def __init__(self,model,final_model=None):
        self.models=(model,final_model)
        self.loaded={}
        self.lock=threading.Lock()
        self.state='loading'
        self.warning=''
        self.label=''

    def engine(self,name):
        if name not in self.loaded:
            os.environ['HF_HUB_OFFLINE']='1'
            os.environ['HF_HUB_DISABLE_TELEMETRY']='1'
            os.environ['TOKENIZERS_PARALLELISM']='false'
            from faster_whisper import WhisperModel
            self.loaded[name]=WhisperModel(str(name),device='cpu',compute_type='int8',
                cpu_threads=min(6,max(1,(os.cpu_count() or 4)//2)),local_files_only=True)
        return self.loaded[name]

    def load(self):
        try:
            self.engine(self.models[0])
            self.label=Path(self.models[0]).name
            self.state='ready'
        except Exception:
            self.state='unavailable'
            self.warning='No local speech model. Set --model to a local model folder, or use the explicit audio-only option.'

    def decode(self,pcm,lang,final=False,offset=0):
        if self.state!='ready':return []
        a=np.frombuffer(pcm,dtype='<i2').astype('float32')/32768
        if len(a)<RATE//3 or float(np.max(np.abs(a)))<.0015:return []
        data=resample_poly(a,1,3).astype('float32')
        with self.lock:
            w=self.engine(self.models[0])
            other=self.models[1]
            if final and other and (not str(other).endswith('.en') or lang=='en'):
                try:w=self.engine(other)
                except Exception:self.warning='Final model unavailable. Used the live model for the final pass.'
            segs,_=w.transcribe(data,language=None if lang=='auto' else lang,beam_size=3 if final else 1,
                  temperature=0,condition_on_previous_text=False,word_timestamps=True,
                  vad_filter=final,vad_parameters=dict(min_silence_duration_ms=460,speech_pad_ms=180),
                  no_speech_threshold=.6)
            words=[]
            for seg in segs:
                for v in seg.words or []:
                    words.append(dict(text=v.word,start=round(offset+float(v.start),3),
                        end=round(offset+float(v.end),3),confidence=round(float(v.probability),3)))
        return words

def timing_text(words):
    return ''.join(w['text'] for w in words).strip()

