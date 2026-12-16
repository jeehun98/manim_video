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
assert last==4860
ends=[7,9,15,19,24,32,35,43,48,55,65,73,80,84,90,98,105,112,119,124,134,139,149,162]
assert [b for a,b,t in data['sentences']]==ends
for a,b,t in data['sentences']:
 assert ' '.join(x for l,r,x in caps if l>=30*a and r<=30*b)==t
print(len(ends),len(caps),last,flush=True)
sheet=Image.new('RGB',(1080,1440))
frames=[90,441,840,1220,1740,2190,2890,3030,3450,3970,4300,4859]
with av.open(str(root/'exports/flip01.mp4')) as video:
 s=video.streams.video[0]
 assert (s.width,s.height,s.average_rate,s.duration*s.time_base,len(video.streams.audio))==(1080,1920,30,162,0)
 for i,fr in enumerate(video.decode(video=0)):
  assert not fr.is_corrupt and fr.pts*fr.time_base*30==i
  if i in frames:
   j=frames.index(i)
   sheet.paste(fr.to_image().resize((270,480)),(j%4*270,j//4*480))
 assert i+1==4860
sheet.save(root/'media/flip01_check.png')
print('decode OK')

import numpy as np
for u in np.linspace(0,1,501):
 angle=.67+.39*math.sin(2*math.pi*u)
 c,s=math.cos(angle),math.sin(angle)
 A=np.array([[c,-s],[s,c]])@np.diag([1,1-2*u])@np.array([[1,.62],[0,1]])
 assert np.isclose(np.linalg.det(A),1-2*u)
 b=.62*math.sin(math.pi*u)
 assert np.isclose(np.linalg.det([[1,b],[b,1-2*u+b*b]]),1-2*u)
 U=np.diag([1,np.exp(1j*math.pi*u)])
 assert np.allclose(U.conj().T@U,np.eye(2))
 if u==.5:assert np.linalg.matrix_rank(A)==1
print('math OK')
