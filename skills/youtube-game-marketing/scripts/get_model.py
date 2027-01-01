"""Download a pinned public multilingual model. No microphone or user files are used."""
import argparse, hashlib
from pathlib import Path
from urllib.request import urlopen
REPO = 'https://huggingface.co/Systran/faster-whisper-tiny/resolve/d90ca5fe260221311c53c58e660288d3deb8d356/'
FILES = {'config.json':2249,'tokenizer.json':2203239,'vocabulary.txt':459861,'model.bin':75538270}
DIGEST = {'config.json':'a73a28cdfe1c43ccc7202fa333d1f89c202477271407ae9a7f19afa52039cac8','tokenizer.json':'fb7b63191e9bb045082c79fd742a3106a12c99513ab30df4a0d47fa6cb6fd0ab','vocabulary.txt':'34ce3fe1c5041027b3f8d42912270993f986dbc4bb34cf27f951e34a1e453913','model.bin':'dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1'}
def download(folder):
    folder=Path(folder).resolve()
    folder.mkdir(exist_ok=True,parents=True)
    for name,length in FILES.items():
        p=folder/name
        if p.exists():
            data=p.read_bytes()
        else:
            with urlopen(REPO+name,timeout=120) as res:
                data=res.read(length+1)
        digest=hashlib.sha256(data).hexdigest()
        if len(data)!=length or (name in DIGEST and digest!=DIGEST[name]):
            raise SystemExit('Unexpected model file. Check the destination and source for '+name)
        if not p.exists():
            with p.open('xb') as f:f.write(data)
        print(name,digest,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('destination',type=Path)
    download(ap.parse_args().destination)

