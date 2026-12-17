from prepare import *
import av,sys,hashlib
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor
from bisect import bisect_right
from PIL import Image
starts=[round(x['a']*.03) for x in cues]+[round(cues[-1]['b']*.03)]
ids=list(shots)
def bounds(n):
 return starts[n-1],starts[(ids+[121])[ids.index(n)+1]-1]
def clip(n):return M/f'{n:03}.mp4'
def render(n):
 from scene import frame
 a,b=bounds(n);path=clip(n)
 sig=hashlib.sha256(b''.join((D/f).read_bytes() for f in ('prepare.py','scene.py','build.py'))+repr(cues[n-1:bisect_right(starts,b-1)]).encode()).hexdigest()
 stamp=path.with_suffix('.sha')
 if path.exists() and stamp.exists() and stamp.read_text()==sig:return
 with av.open(str(path),'w') as out:
  v=out.add_stream('libx264',rate=30);v.width=1920;v.height=1080;v.pix_fmt='yuv420p';v.options={'preset':'veryfast','crf':'17','bf':'0','threads':'3'}
  for f in range(a,b):
   i=bisect_right(starts,f);p=(f-starts[i-1])/(starts[i]-starts[i-1])
   im=frame(i,p)
   pic=av.VideoFrame.from_image(im);pic.pts=f-a
   out.mux(v.encode(pic))
  out.mux(v.encode())
 with av.open(str(path)) as src:assert src.streams.video[0].frames==b-a
 save(stamp,sig);print(n,b,flush=True)
dest=E/'인공지능_인식_롱폼.mp4'
def mux():
 with av.open(str(clip(1))) as sample,av.open(str(audio)) as sound,av.open(str(dest),'w',options={'movflags':'+faststart'}) as out:
  video=out.add_stream_from_template(sample.streams.video[0]);aud=out.add_stream('aac',rate=44100);aud.layout='mono';aud.bit_rate=192000
  out.metadata['title']='인간은 인공지능의 능력을 어디까지 인식할 수 있을까?'
  out.set_chapters([dict(id=j,start=cues[n-1]['a'],end=cues[chap[j+1]-1]['a'] if j<7 else 725903,time_base=Fraction(1,1000),metadata={'title':names[j]}) for j,n in enumerate(chap)])
  data=iter(sound.decode(audio=0));samples=0
  for n in ids:
   start,end=bounds(n)
   with av.open(str(clip(n))) as src:
    for pkt in src.demux(video=0):
     if pkt.pts is None:continue
     offset=round(Fraction(start,30)/pkt.time_base);pkt.pts+=offset;pkt.dts+=offset
     while samples/44100<=float(pkt.pts*pkt.time_base):
      af=next(data,None)
      if af is None:break
      af.pts=samples;af.time_base=Fraction(1,44100);samples+=af.samples;out.mux(aud.encode(af))
     pkt.stream=video;out.mux(pkt)
  for af in data:
   af.pts=samples;af.time_base=Fraction(1,44100);samples+=af.samples;out.mux(aud.encode(af))
  out.mux(aud.encode())
 with av.open(str(dest)) as src:
  v=src.streams.video[0];a=src.streams.audio[0];report=dict(frames=v.frames,fps=float(v.average_rate),size=[v.width,v.height],duration=float(v.duration*v.time_base),audio=float(a.duration*a.time_base),chapters=len(src.chapters()),cues=len(cues))
  print(report);assert v.frames==starts[-1] and v.average_rate==30 and report['size']==[1920,1080] and abs(report['audio']-725.903)<.03 and report['chapters']==8
  last=-1
  for pkt in src.demux(video=0):
   if pkt.pts is not None:
    idx=round(pkt.pts*pkt.time_base*30);assert idx==last+1;last=idx
  assert last+1==starts[-1]
  save(D/'verification.json',json.dumps(report,indent=2))
if __name__=='__main__':
 if 'mux' not in sys.argv:
  with ProcessPoolExecutor(4) as pool:list(pool.map(render,[int(i) for i in sys.argv[1:]] or ids))
 if len(sys.argv)==1 or 'mux' in sys.argv:mux()
