"""Check rendered motion across early, middle and late thirds, excluding titles.

This detects a token entrance followed by a static slide. Meaning is reviewed
against animation_audit.json and the representative scene previews separately.
"""
from pathlib import Path
import argparse,hashlib,json,subprocess
import numpy as np
R=Path(__file__).resolve().parent;W=R.parents[1]

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--scenes');args=parser.parse_args()
 selected=set(args.scenes.split(',')) if args.scenes else None
 manifest=json.loads((R/'manifest.json').read_text(encoding='utf-8'));report=[]
 previous={x['scene']:x for x in json.loads((R/'motion_verification.json').read_text(encoding='utf-8'))['scenes']} if selected else {}
 for m in manifest:
  path=W/'media/precision_and_structure/final'/f"{m['id']}.mp4"
  if selected and m['id'] not in selected:
   cached=previous[m['id']];assert cached['sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
   report.append(cached);continue
  raw=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-i',str(path),'-vf','fps=2,scale=160:90,format=gray,crop=148:68:6:18','-f','rawvideo','-pix_fmt','gray','pipe:1'])
  frames=np.frombuffer(raw,dtype=np.uint8).reshape((-1,68,148)).astype(np.int16)
  differences=np.mean(abs(np.diff(frames,axis=0)),axis=(1,2))
  active=differences>.025;thirds=np.array_split(active,3)
  counts=[int(np.sum(x)) for x in thirds]
  audit=json.loads((R/m['directory']/'animation_audit.json').read_text(encoding='utf-8'))
  assert all(c>0 for c in counts),(m['id'],'no explanatory movement in a temporal third',counts)
  assert audit['animated_seconds']>=.9*m['duration_seconds']
  report.append(dict(scene=m['id'],samples=len(frames),active_pair_fraction=float(np.mean(active)),active_pairs_by_third=counts,explanatory_events=len(audit['events']),sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
  print('MOTION',m['id'],counts,flush=True)
 (R/'motion_verification.json').write_text(json.dumps(dict(source='rendered scene clips, title region excluded',scenes=report),ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':main()
