"""Verify the export, including timing of the burned-in captions."""
import json,re,subprocess
import numpy as np
import scene as sc
from pathlib import Path
here=Path(__file__).resolve().parent
out=here.parents[1]/'exports/complexflow02.mp4'
meta=sc.meta
rows=meta['sentences'];caps=meta['captions_ms']
gaps=[(x['end_ms'],y['start_ms']) for x,y in zip(rows,rows[1:]) if x['end_ms']!=y['start_ms']]
assert gaps==[(47550,49550),(56200,58200),(79500,81500),(87250,90250),(103100,105100),(119500,123500),(138450,141450),(157800,159800)]
assert sum(y-x for x,y in gaps)==20000
assert len(rows)==25 and rows[0]['start_ms']==0 and rows[-1]['end_ms']==179000
for row in rows:
 a,b=row['start_ms'],row['end_ms']
 pieces=[(x,y,s) for x,y,s in caps if a<=x<y<=b]
 assert ' '.join(' '.join(s.split()) for x,y,s in pieces)==row['text']
 assert pieces[0][0]==a and pieces[-1][1]==b
 assert all(u[1]==v[0] for u,v in zip(pieces,pieces[1:]))
for a,b,s in caps:
 assert len(s.splitlines())<=2 and b-a>1000
 for line in s.splitlines():
  g=sc.glyph(line,48,0)
  assert 502-g.get_width()/2>49 and 502+g.get_width()/2<955 and g.get_height()<68
for center,g in [(0j,0),(sc.C,0),(sc.C,.19),(sc.C,.38)]:
 z,V,psi=sc.streams(center,g)
 R=abs(1-center);q=z-center
 assert np.min(abs(q))>R
 assert np.max(abs(q.imag*(1-(R/abs(q))**2)+g*np.log(abs(q)/R)-psi))<1e-9
 for m in [0,.5,1]:
  A,T=sc.flow_data(center,g,m)
  assert np.all(np.diff(T)>0) and np.isfinite(A).all()
assert abs(sc.exit_path(.38)[0]-2)<1e-10
assert abs(1-(sc.R0/(1-sc.C))**2+.38j/(1-sc.C))<1e-12
assert np.max(abs(sc.outline(0,1,1).imag))<1e-12
assert sc.sample(0,1)[1]>sc.sample(0,-1)[1]
print('Timing and model checks passed. Max caption width',max(sc.glyph(l,48,0).get_width() for _,_,s in caps for l in s.splitlines()))
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))
v,a=info['streams']
print(v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'],v['duration'],a['duration'])
assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(1080,1920,'30/1','5370')
assert all(abs(float(x['duration'])-179)<.002 for x in (a,v))
with sc.av.open(str(out)) as inp:
 n=0
 for f in inp.decode(video=0):
  assert abs(float(f.time)-n/30)<.00001
  plane=np.frombuffer(f.planes[0],np.uint8).reshape(-1,f.planes[0].line_size)[:1920,:1080]
  on=any(l*30<=(n+.5)*1000<r*30 for l,r,_ in caps)
  assert (plane[1580:1750,20:965].max()>150)==on,n
  assert plane[1755:].max()<80 and plane[1580:,969:].max()<80
  n+=1
 assert n==5370
sound=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(out),'-map','0:a:0','-f','s16le','-']),'<i2')
assert len(sound)>=179*44100
for x,y in gaps:
 assert np.max(np.abs(sound[round(x*44.1):round(y*44.1)]))<420
for row in rows:
 assert np.max(abs(sound[round(row['start_ms']*44.1):round(row['end_ms']*44.1)]))>1000
print('Verified full decode, caption visibility, audio and eight pauses.')
