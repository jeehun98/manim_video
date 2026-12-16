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
assert last==5130
ends=[4,12,17,26,30,36,41,48,51,55,63,71,76,82,86,92,97,106,116,124,127,138,143,154,164,171]
assert [b for a,b,t in data['sentences']]==ends
for a,b,t in data['sentences']:
 assert ' '.join(x for l,r,x in caps if l>=30*a and r<=30*b)==t
print(len(ends),len(caps),last,flush=True)
sheet=Image.new('RGB',(1080,1440))
frames=[298,961,1470,2255,2371,2609,3120,3460,3671,3880,4619,5129]
with av.open(str(root/'exports/vote01.mp4')) as video:
 s=video.streams.video[0]
 assert (s.width,s.height,s.average_rate,s.duration*s.time_base,len(video.streams.audio))==(1080,1920,30,171,0)
 for i,fr in enumerate(video.decode(video=0)):
  assert not fr.is_corrupt and fr.pts*fr.time_base*30==i
  if i in frames:
   j=frames.index(i)
   sheet.paste(fr.to_image().resize((270,480)),(j%4*270,j//4*480))
 assert i+1==5130
sheet.save(root/'media/vote01_check.png')
print('decode OK')


def score(rows):
 return tuple(sum(2-s.index(c) for s in rows) for c in 'ABC')
before=['ACB']*3+['BAC']*2
after=['ABC']*3+['BCA']*2
assert score(before)==(8,4,3) and score(after)==(6,7,2)
assert all(a.replace('C','')==b.replace('C','') for a,b in zip(before,after))
for x,y in ('AB','BC','CA'):
 assert sum(s.index(x)<s.index(y) for s in ('ABC','BCA','CAB'))==2
assert [x for _,_,x in data['sentences']]==[x.split(' ',1)[1].replace('|',' ') for x in (D/'script.txt').read_text('utf8').splitlines()]
(root/'exports/vote01.srt').write_bytes((D/'captions.srt').read_bytes())
print('math and narration OK')
