from pathlib import Path
import json, av, re, math
from PIL import Image
D=Path(__file__).resolve().parent
root=D.parents[1]
data=json.loads((D/'timing.json').read_text('utf8'))
caps=data['captions']
last=0
def stamp(f):
 m,r=divmod(round(f*1000/30),60000)
 return f'00:{m:02}:{r//1000:02},{r%1000:03}'
srt=(D/'captions.srt').read_text('utf8').strip().split('\n\n')
assert len(srt)==len(caps)
for i,(a,b,t) in enumerate(caps):
 assert a==last<b
 assert srt[i]==f'{i+1}\n{stamp(a)} --> {stamp(b)}\n{t}'
 last=b
assert last==5250
ends=[6,12,14,18,23,28,36,43,50,57,62,67,75,81,84,90,97,103,112,120,127,132,138,147,155,162,168,175]
assert [b for a,b,t in data['sentences']]==ends
for a,b,t in data['sentences']:
 assert ' '.join(x for l,r,x in caps if l>=30*a and r<=30*b)==t
print(len(ends),len(caps),last,flush=True)
sheet=Image.new('RGB',(1080,1440))
frames=[330,796,1270,1710,2210,2530,3050,3510,4090,4420,4840,5249]
with av.open(str(root/'exports/inverse01.mp4')) as video:
 s=video.streams.video[0]
 assert (s.width,s.height,s.average_rate,s.duration*s.time_base,len(video.streams.audio))==(1080,1920,30,175,0)
 for i,fr in enumerate(video.decode(video=0)):
  assert not fr.is_corrupt and fr.pts*fr.time_base*30==i
  if i in frames:
   j=frames.index(i)
   sheet.paste(fr.to_image().resize((270,480)),(j%4*270,j//4*480))
 assert i+1==5250
sheet.save(root/'media/inverse01_check.png')
print('decode OK')

import numpy as np

T=np.array([[.75,.25],[.25,.75]])
inv=np.linalg.inv(T)
assert np.isclose(np.linalg.det(T),.5) and np.allclose(inv,[[1.5,-.5],[-.5,1.5]])
for x,y in [([.74,.26],[.98,.02]),([.9,.1],[1.3,-.3])]:
 assert np.allclose(inv@x,y)
p=np.linspace(0,1,1001)
dist=np.stack([p,1-p])
assert np.allclose((T@dist)[0],.25+.5*p) and np.allclose(inv@T@dist,dist)
assert np.array_equal(np.min(inv@dist,axis=0)>=-1e-10,(p>=.25)&(p<=.75))
for a in p*math.pi/2:
 c,s=math.cos(a),math.sin(a);U=np.array([[c,-s],[s,c]])
 assert np.allclose(U.T@U,np.eye(2))
assert [x for _,_,x in data['sentences']]==[x.split(' ',1)[1].replace('|',' ') for x in (D/'script.txt').read_text('utf8').splitlines()]
(root/'exports/inverse01.srt').write_bytes((D/'captions.srt').read_bytes())
print('math and narration OK')
