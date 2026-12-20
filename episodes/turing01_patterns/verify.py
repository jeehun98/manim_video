from prepare import root,here,src,ms,font
from model import field,star,sigma,peaks,L,N
import av,subprocess,json,numpy as np
from PIL import Image
from model import work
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
 assert last<=a<b<=180000 and len(s.splitlines())<=2
 assert max(map(font.getlength,s.splitlines()))<=847
 last=b
assert sigma(star)>0>max(sigma(6),sigma(21))
for seed in (5,7,12):
 hist=field(seed)[0]
 freq=np.fft.fftfreq(N)*N
 ring=np.rint(np.hypot(freq[:,None],freq[None,:])).astype(int)
 a=hist[-1]
 power=np.bincount(ring.ravel(),abs(np.fft.fft2(a-a.mean())).ravel()**2)
 period=L/(1+power[1:].argmax())
 assert period==10.5 and abs(period-star)<.5
 assert hist[100].std()>hist[0].std()
 print(seed,period,peaks(a)[1])
pts=peaks(field()[0][-1])[0].tolist()
assert [90,74] in pts and [103,89] in pts
for mode in ('diff','react'):
 ar=field(5,mode)[0]
 assert np.array_equal(ar[0],field()[0][0]) and ar[-1].std()<.001
file=root/'exports/turing01.mp4'
times=[11,23,37,79,91,107,111,114,123,131,143.8,154,164,175.5,179.7]
sheet=Image.new('RGB',(225*5,400*3))
with av.open(str(file)) as movie:
 video=movie.streams.video[0];audio=movie.streams.audio[0]
 assert (video.width,video.height,video.average_rate)==(1080,1920,30)
 assert video.frames==5400 and video.duration*video.time_base==180
 assert abs(float(audio.duration*audio.time_base)-179.751)<.05
 video.thread_type='AUTO'
 for i,frame in enumerate(movie.decode(video=0)):
  assert frame.pts*frame.time_base*30==i
  if i/30 in times:
   j=times.index(i/30)
   sheet.paste(frame.to_image().resize((225,400)),(225*(j%5),400*(j//5)))
 assert i==5399
sheet.save(work/'final.jpg',quality=96)
def samples(f):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(f),'-vn','-ac','1','-ar','8000','-f','f32le','-']),'<f4')
a=samples(src);b=samples(file)
assert abs(len(a)-len(b))<512
for t in (1,45,90,120,174):
 k=t*8000
 assert np.corrcoef(a[k:k+32000],b[k:k+32000])[0,1]>.98
print('5400 frames, audio aligned,',len(caps),'cues')
