"""Two-way file handoff for the active editor. Never publishes or calls an API."""
from __future__ import annotations
import argparse, hashlib,json,re
from pathlib import Path
from voice_audio import save,read,digest

CHECKS=('listened','transcript_matches','claims_supported','identity_checked',
        'respect_and_context','developer_intent','visuals_feasible')
CUTS=('game','plain','annotated','drawing')
def stamp(d):
    return hashlib.sha256(json.dumps(d,ensure_ascii=False,sort_keys=True).encode('utf8')).hexdigest()

def audit(text,timed):
    """Local hints only. Avoid echoing any possible personal details into logs."""
    rules=[
        (r'https?://|[\w.+-]+@[\w.-]+|(?<!\w)@[a-z0-9_]+|(?:\+?\d[\d ().-]*){8,}|(?:[a-z]:\\|/users/|/home/)', 'Check links, contact details, handles and local paths.'),
        (r'\b(?:my (?:real name|address|school|employer)|i live (?:at|in)|call me at|my account)\b','Check for identity details in the recording and picture.'),
        (r'\b(?:everyone|never|always|guaranteed|impossible|the only|the first game|all players)\b','Verify broad claims against the actual edition.'),
        (r'\d','Check numbers, units and names against the source.'),
        (r'\b(?:idiots?|morons?|losers?|stupid|pathetic|trash)\b','Listen in context. Would describing the problem directly be clearer?')]
    signals=[message for pat,message in rules if re.search(pat,text,re.I)]
    weak=[round(float(w['start']),1) for w in timed if w.get('confidence',1)<.58]
    if weak:signals.append('Listen again at '+', '.join(str(t)+' s' for t in weak[:9])+'. These words had weaker recognition.')
    if not timed:signals.append('No timed words. Confirm the entire recording by ear.')
    return signals

def candidate(b,p,voice):
    if b.get('visual') not in CUTS:raise ValueError('Choose a picture treatment.')
    t=b.get('transcript','').strip();notes=b.get('notes','').strip()
    if not t or len(t)>130000 or len(notes)>10000:raise ValueError('Review the text and take notes first.')
    return dict(brief=read(p/'take.json')['brief'],take=p.name,profile=b['profile'],visual=b['visual'],
                transcript=t,notes=notes,voice_sha256=digest(voice))

def request_review(root,key,item,voice,timed):
    import shutil
    dest=root/key
    dest.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(voice,dest/'audition.wav')
    content=dict(review=key,candidate=item,fingerprint=stamp(item),flags=audit(item['transcript'],timed),
                 timings=[{k:w[k] for k in ('start','end','confidence')} for w in timed],
                 purpose='Review only. Use the selected audio locally. No editing, publication or training.')
    save(dest/'request.json',content)
    save(dest/'reply-template.json',dict(review=key,fingerprint=stamp(item),decision='revise',
        checks={k:False for k in CHECKS},observations=[],suggested_text='',summary='',
        spoken_change_needed=False))
    return content

def verify_request(req):
    d=read(req/'request.json')
    if (req.name!=d['review'] or stamp(d['candidate'])!=d['fingerprint'] or
          digest(req/'audition.wav')!=d['candidate']['voice_sha256']):
        raise ValueError('The take or review has changed. Start a fresh review.')
    return d

def check_reply(d,response):
    if response['review']!=d['review'] or response['fingerprint']!=d['fingerprint']:
        raise ValueError('This review is for a different take.')
    if response['decision'] not in ('revise','agree') or not str(response['summary']).strip():
        raise ValueError('Provide a decision and a brief human-readable explanation.')
    if not isinstance(response['observations'],list) or not all(isinstance(x,str) for x in response['observations']):
        raise ValueError('Use a list of concise observations.')
    if not isinstance(response.get('suggested_text'),str):raise ValueError('Use plain text for a proposed revision.')
    if response['decision']=='agree':
        if not all(response.get('checks',{}).get(k) is True for k in CHECKS):
            raise ValueError('Agreement needs listening, evidence and safety checks.')
        if response.get('spoken_change_needed') is not False or response['suggested_text'].strip() not in ('',d['candidate']['transcript']):
            raise ValueError('Resolve the spoken or text change before agreement.')
    return response

def approve(root,key,current):
    if not re.fullmatch(r'[0-9]{8}-[0-9]{6}-[0-9a-f]{10}',key):raise ValueError('Request a local editor review first.')
    req=root/key
    d=verify_request(req)
    if d['candidate']!=current:raise ValueError('Something changed. Ask the editor to review this version.')
    if not (req/'response.json').is_file():raise ValueError('The editor has not finished checking this version.')
    reply=check_reply(d,read(req/'response.json'))
    if reply['decision']!='agree':raise ValueError('Decide on the suggested changes and submit a new review.')
    return d['fingerprint']

def respond(req,answer):
    req=Path(req).resolve()
    q=verify_request(req)
    response=check_reply(q,read(answer))
    if (req/'response.json').exists():raise ValueError('Already reviewed. Request another review for changes.')
    save(req/'response.json',response)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request_directory',type=Path)
    parser.add_argument('answer_json',type=Path)
    a=parser.parse_args()
    respond(a.request_directory,a.answer_json)
    print('Review available in the local recorder. Owner approval is separate.')

