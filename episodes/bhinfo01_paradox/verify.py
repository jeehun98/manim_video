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
assert last==5280
ends=[6,10,14,21,28,33,37,44,50,57,61,65,72,78,83,90,95,102,108,112,115,120,130,139,145,150,157,165,176]
assert [b for a,b,t in data['sentences']]==ends
for a,b,t in data['sentences']:
 assert ' '.join(x for l,r,x in caps if l>=30*a and r<=30*b)==t
print(len(ends),len(caps),last,flush=True)
sheet=Image.new('RGB',(1080,1440))
frames=[30,490,1460,2040,2690,3000,3850,4315,4499,4670,4910,5249]
with av.open(str(root/'exports/bhinfo01.mp4')) as video:
 s=video.streams.video[0]
 assert (s.width,s.height,s.average_rate,s.duration*s.time_base,len(video.streams.audio))==(1080,1920,30,176,0)
 for i,fr in enumerate(video.decode(video=0)):
  assert not fr.is_corrupt and fr.pts*fr.time_base*30==i
  if i in frames:
   j=frames.index(i)
   sheet.paste(fr.to_image().resize((270,480)),(j%4*270,j//4*480))
 assert i+1==5280
sheet.save(root/'media/bhinfo01_check.png')
print('decode OK')



import numpy as np
for a in np.linspace(0,2.34,601):
 c,s=math.cos(a),math.sin(a)
 u=np.array([[c,-s],[s,c]])
 assert np.allclose(u.T@u,np.eye(2))
assert ''.join(str(int(a)^int(b)) for a,b in zip('10110100','11100001'))=='01010101'
assert [x for _,_,x in data['sentences']]==[x.split(' ',1)[1].replace('|',' ') for x in (D/'script.txt').read_text('utf8').splitlines()]
(root/'exports/bhinfo01.srt').write_bytes((D/'captions.srt').read_bytes())
print('math and narration OK')
