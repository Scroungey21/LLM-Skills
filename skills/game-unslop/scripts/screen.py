"""Read-only, offline candidate finder. JSON on stdout. See references/screen.md."""
import argparse
from collections import defaultdict
from itertools import combinations
from pathlib import Path
from statistics import median
from math import isfinite
import hashlib
import json
import sys
from PIL import Image, ImageStat

def measure(path, rect=None):
    with Image.open(path) as src:
        w, h = src.size
        x, y, r, b = rect if rect is not None else (0, 0, w, h)
        if not all(type(v) is int for v in (x,y,r,b)) or not (0 <= x < r <= w and 0 <= y < b <= h):
            raise ValueError("rect must be [left,top,right,bottom] in image pixels")
        im = src.crop((x,y,r,b)).convert("RGBA")
    alpha = im.getchannel("A")
    box = alpha.getbbox()
    if not box:
        raise ValueError("empty alpha")
    digest = hashlib.sha256(str(im.size).encode()+im.tobytes()).hexdigest()
    w,h = im.size
    # A neutral backing is only used in memory for pixel statistics.
    base = Image.new("RGB", im.size,(128,128,128))
    base.paste(im, mask=alpha)
    gray = base.convert("L")
    hist = gray.histogram()
    def pct(q):
        acc=0
        for i,n in enumerate(hist):
            acc+=n
            if acc>=q*w*h:
                return i
    values={"ratio":w/h, "value_span":pct(.95)-pct(.05), "median":pct(.5)}
    if alpha.getextrema()[0]<255:
        values.update(foot_gap=(h-box[3])/h, occupied_height=(box[3]-box[1])/h)
    # A polarity-independent map of local edges and retained structure.
    small=gray.resize((48,24),Image.Resampling.BOX)
    px=small.load()
    m=[max(abs(px[i,j]-px[i+1,j]),abs(px[i,j]-px[i,j+1]))
       for j in range(23) for i in range(47)]
    values["edge_fraction"]=sum(v>=24 for v in m)/len(m)
    values["mean_rgb"]=[round(v,1) for v in ImageStat.Stat(base).mean]
    norm=sum(t*t for t in m)**.5
    return {k:round(v,4) if isinstance(v,float) else v for k,v in values.items()}, digest, [t/norm for t in m] if norm else []

def screen(rows,base):
    groups=defaultdict(list)
    result={"measurements":[], "review":[], "skipped":[]}
    for i,row in enumerate(rows):
        try:
            p=Path(row["file"])
            role=row.get("group","assets")
            if not isinstance(role,str) or not role.strip():
                raise ValueError("need a peer group")
            metrics,checksum,m=measure(base/p,row.get("rect"))
            for key in ("angle","size","x"):
                if key in row:
                    n=float(row[key])
                    if not isfinite(n):
                        raise ValueError(key)
                    metrics[key]=n
            entry={"index":i,"file":str(p),"group":role,"rect":row.get("rect"),"metrics":metrics}
            result["measurements"].append(entry)
            groups[role].append((entry,checksum,m))
        except (ValueError,KeyError,OSError,TypeError,Image.DecompressionBombError) as exc:
            result["skipped"].append({"index":i,"reason":str(exc)})
    for g,items in groups.items():
        def flag(reason, peers, evidence):
            result["review"].append(dict(group=g,check=reason,indices=[p[0]["index"] for p in peers],evidence=evidence))
        buckets=defaultdict(list)
        for item in items:
            buckets[item[1]].append(item)
        for dup in buckets.values():
            if len(dup)>1:
                flag("same pixels",dup,"Check intended reuse or a repeated capture.")
        unique=[v[0] for v in buckets.values()]
        for a,b in combinations(unique,2):
            if not a[2] or not b[2]:
                continue
            score=sum(v*w for v,w in zip(a[2],b[2]))
            if score>=.91:
                flag("similar edge layout",[a,b],round(score,3))
        for key,floor in dict(value_span=30,median=35,edge_fraction=.09,foot_gap=.035,
                              occupied_height=.12,ratio=.15,size=0).items():
            peers=[a for a in items if key in a[0]["metrics"]]
            if len(peers)<4:
                continue
            vals=[a[0]["metrics"][key] for a in peers]
            c=median(vals)
            mad=median(abs(v-c) for v in vals)
            cutoff=max(4.5*mad,abs(c)*.2 if key in ("ratio","size") else 0,floor)
            for a,v in zip(peers,vals):
                if abs(v-c)>cutoff:
                    flag(key+" differs from peers",[a],dict(observed=v,median=c,count=len(vals)))
        for key in ("angle","x","size"):
            if len(items)<4 or not all(key in a[0]["metrics"] for a in items):
                continue
            vals=[a[0]["metrics"][key] for a in items]
            deltas=[b-a for a,b in zip(vals,vals[1:])]
            if key=="angle":
                deltas=[(d+180)%360-180 for d in deltas]
            for period in (1,2,3):
                if len(deltas)<2*period or max(map(abs,deltas))<1e-6:
                    continue
                if all(abs(d-deltas[j%period])<=max(1e-6,abs(d)*.025) for j,d in enumerate(deltas)):
                    flag("repeating "+key+" steps",items,deltas[:period])
                    break
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path,help="Folder of peers or JSON list")
    source=parser.parse_args().source
    if source.is_dir():
        rows=[dict(file=f.name) for f in sorted(source.iterdir()) if f.suffix.lower() in (".png",".jpg",".jpeg",".webp")]
        root=source
    else:
        rows=json.loads(source.read_text(encoding="utf-8-sig"))
        root=source.parent
    if not isinstance(rows,list) or not rows:
        parser.error("supply a nonempty list or image folder")
    report=screen(rows,root)
    print(json.dumps(report,indent=2))
    return 2 if report["skipped"] else 0

if __name__=="__main__":
    sys.exit(main())
