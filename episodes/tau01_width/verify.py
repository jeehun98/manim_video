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
assert last==4920
ends=[3,9,13,18,23,30,33,40,45,49,53,60,66,73,78,80,83,87,95,100,104,107,113,117,120,126,133,138,146,155,164]
assert [b for a,b,t in data['sentences']]==ends
for a,b,t in data['sentences']:
 assert ' '.join(x for l,r,x in caps if l>=30*a and r<=30*b)==t
for n in [1,2,3,4,6,8,12,24,48,96]:
 for angle in (math.pi,math.pi/2):
  h=3*n*math.sin(angle/(3*n))*math.pi/(2*angle)
  assert h<math.pi/2 and (n<96 or math.pi/2-h<.00004)
print(len(ends),len(caps),last,flush=True)
sheet=Image.new('RGB',(1080,1440))
frames=[634,825,1170,1600,1740,2670,2820,3330,3495,4230,4500,4870]
with av.open(str(root/'exports/tau01.mp4')) as video:
 s=video.streams.video[0]
 assert (s.width,s.height,s.average_rate,s.duration*s.time_base,len(video.streams.audio))==(1080,1920,30,164,0)
 for i,fr in enumerate(video.decode(video=0)):
  assert fr.pts*fr.time_base*30==i
  if i in frames:
   j=frames.index(i)
   sheet.paste(fr.to_image().resize((270,480)),(j%4*270,j//4*480))
 assert i+1==4920
sheet.save(root/'media/tau01_check.png')
print('decode OK')
