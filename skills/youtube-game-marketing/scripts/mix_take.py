"""Mix one doubly approved audition into a separate review cut. No synthesis."""
import argparse,json,math,shutil,subprocess
from pathlib import Path
from voice_audio import read,digest,wav_info,HIDDEN
def probed(p):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)],**HIDDEN))

def mix(take,video,out,episode,bed=None,offset=0.0,level=-4,voice_gain=0.0):
    d=read(take/'handoff.json')
    if not d.get('owner_approved') or not d.get('agreed') or not d['permissions']['draft_edit'] or d['video']!=episode:
        raise ValueError('Choose the agreed take and supply its exact video key.')
    if d['visual']=='game':raise ValueError('This cut is game audio only. Use the approved captions and leave the voice out.')
    if out.exists() or out.suffix.lower()!='.mp4':raise ValueError('Choose an unused .mp4 destination outside all inputs.')
    for name in ('voice.wav','transcript.txt','timing.json'):
        if digest(take/name)!=d['files'][name]:raise ValueError('Changed handoff. Ask for review again.')
    if not (math.isfinite(offset) and offset>=0 and -40<=level<=0 and -20<=voice_gain<=20):
        raise ValueError('Check start time and gains.')
    pic=probed(video)
    vs=next(s for s in pic['streams'] if s['codec_type']=='video')
    duration=float(vs.get('duration') or pic['format']['duration'])
    if offset+wav_info(take/'voice.wav')['samples']/48000>duration+.002:
        raise ValueError('The voice exceeds the available picture. Choose a longer genuine take or record a shorter line.')
    args=['ffmpeg','-nostdin','-v','error','-n','-i',str(video),'-i',str(take/'voice.wav')]
    # Supplying a bed is explicit. Input picture audio is never reused by accident.
    source='[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=%.3fdB,adelay=%dS:all=1,apad,atrim=duration=%.7f'%(voice_gain,round(offset*48000),duration)
    if bed:
        if float(probed(bed)['format']['duration'])+.03<duration:raise ValueError('The approved sound bed is shorter than the picture.')
        args+=['-i',str(bed)]
        graph=source+'[v];[2:a:0]aresample=48000,aformat=channel_layouts=stereo,volume=%.3fdB,atrim=duration=%.7f[fx];[v][fx]amix=inputs=2:normalize=0:duration=first,'%(level,duration)
    else:graph=source+','
    graph+='alimiter=limit=0.78:level=0:latency=1[a]'
    args+=['-filter_complex',graph,'-map','0:v:0','-map','[a]','-map_metadata','-1','-map_chapters','-1',
           '-c:v','copy','-c:a','aac','-b:a','224k','-ar','48000','-movflags','+faststart',str(out)]
    subprocess.run(args,check=True,**HIDDEN)
    streams=probed(out)['streams']
    assert len(streams)==2 and abs(float(streams[1]['duration'])-duration)<.07
    return {'take':d['take'],'revision':d['revision'],'episode':episode,'duration':duration,'permission':'Private edit only'}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for x in ('take','video','out'):p.add_argument(x,type=Path)
    p.add_argument('--episode',required=True,help='Full video key from the approved handoff')
    p.add_argument('--bed',type=Path,help='Explicit synchronized game-only audio. Without this, just the developer is heard.')
    p.add_argument('--offset',type=float,default=0)
    p.add_argument('--level',type=float,default=-4,help='Game bed trim in dB')
    p.add_argument('--voice-gain',type=float,default=0)
    a=p.parse_args()
    try:print(json.dumps(mix(**vars(a)),indent=2))
    except ValueError as e:p.error(str(e))

