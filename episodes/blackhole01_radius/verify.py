from prepare import root,here,src,ms,font

import av,subprocess,json,numpy as np
from PIL import Image
from prepare import work
meta=json.loads((here/'timing.json').read_text(encoding='utf8'))
caps=meta['captions_ms']
assert len(meta['sentences'])==34
def norm(s):return ''.join(s.split())
for block,row in zip(src.with_suffix('.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'),meta['sentences'],strict=True):
 i,span,msg=block.splitlines()
 a,b=map(ms,span.split(' --> '))
 assert (a,b,msg)==(row['start_ms'],row['end_ms'],row['text'])
 cuts=[x for x in caps if a<=x[0]<b]
 assert cuts[0][0]==a and cuts[-1][1]==b and norm(msg)==norm(''.join(x[2] for x in cuts))
 assert all(x[1]==y[0] for x,y in zip(cuts,cuts[1:]))
last=0
for a,b,s in caps:
 assert last<=a<b<=179500 and len(s.splitlines())<=2
 assert max(map(font.getlength,s.splitlines()))<=847
 last=b
mu=3.986004418e14
rs=2*mu/299792458**2
assert round(rs*1000,1)==8.9 and round(200*rs,1)==1.8
assert round((2*mu/6371000)**.5/1000,1)==11.2
assert abs(2*1.3271244e20/299792458**2-2950)<5
print(len(caps),'cues',max(font.getlength(l) for _,_,v in caps for l in v.splitlines()))
file=root/'exports/blackhole01.mp4'
times=[1,12,32,42,53,73,94.7,110,118,132,146,157,163,173,179]
sheet=Image.new('RGB',(225*5,400*3))
with av.open(str(file)) as movie:
 video=movie.streams.video[0];audio=movie.streams.audio[0]
 assert (video.width,video.height,video.average_rate)==(1080,1920,30)
 assert video.frames==5385 and video.duration*video.time_base==179.5
 assert abs(float(audio.duration*audio.time_base)-179.5)<.05
 video.thread_type='AUTO'
 for i,frame in enumerate(movie.decode(video=0)):
  assert frame.pts*frame.time_base*30==i
  if i/30 in times:
   j=times.index(i/30)
   sheet.paste(frame.to_image().resize((225,400)),(225*(j%5),400*(j//5)))
 assert i==5384
sheet.save(work/'final.jpg',quality=96)
def samples(f):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(f),'-vn','-ac','1','-ar','8000','-f','f32le','-']),'<f4')
a=samples(src);b=samples(file)
assert abs(len(a)-len(b))<512
for t in (1,45,90,120,174):
 k=t*8000
 assert np.corrcoef(a[k:k+32000],b[k:k+32000])[0,1]>.98
print('5385 frames, audio aligned,',len(caps),'cues')
