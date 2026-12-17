from scene import *
import subprocess as sp
root=Path(__file__).resolve().parents[3]
dest=root/'exports'
audio=dest/'양자순간이동.mp3'
preview='--preview' in sys.argv
w,h,fps=(360,640,15) if preview else (1080,1920,30)
out=dest/('양자순간이동_preview.mp4' if preview else '양자순간이동.mp4')
def probe(file):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))['streams']
assert (dest/'양자순간이동.srt').read_bytes()==Path('captions.srt').read_bytes()
length=float(probe(audio)[0]['duration'])
assert abs(length-ends[-1])<.002
for a,b,s in rows:
 assert ' '.join(' '.join(ls) for _,ls in captions(s))==s
 assert max(len(ls) for _,ls in captions(s))<=3
for bits in itertools.product((0,1),repeat=3):
 assert sum(bits[i]==bits[j] for i,j in itertools.permutations(range(3),2))>=2
assert abs((1+cos(2*pi/3))/2-.25)<1e-9
for swap,sign in itertools.product(range(2),repeat=2):
 x,y=1+2j,3-4j
 a,b=x,y*(-1)**sign
 if swap:a,b=b,a
 if swap:a,b=b,a
 assert (a,b*(-1)**sign)==(x,y)
cam=FilmCamera(pixel_width=w,pixel_height=h);cam.fast=True;cam.clock=ValueTracker()
path=root/'media'/'quantum15';path.mkdir(exist_ok=True,parents=True)
tmp=path/'base.mp4'
count=round(length*fps)
with av.open(str(tmp),'w') as file:
 stream=file.add_stream('libx264',rate=fps);stream.width=w;stream.height=h;stream.pix_fmt='yuv420p';stream.options={'preset':'veryfast','crf':'16','threads':'6'}
 for i in range(count):
  cam.clock.set_value(i/fps);cam.capture_mobjects([])
  pic=av.VideoFrame.from_ndarray(cam.pixel_array,format='bgra')
  for packet in stream.encode(pic):file.mux(packet)
 for packet in stream.encode():file.mux(packet)
sp.run(['ffmpeg','-v','error','-y','-i',str(tmp),'-i',str(audio),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',str(out)],check=True)
v,a=probe(out)
assert (int(v['nb_frames']),v['width'],v['height'],v['r_frame_rate'])==(count,w,h,f'{fps}/1')
assert max(abs(float(r['duration'])-length) for r in [v,a])<1/fps
sp.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
with av.open(str(out)) as video:
 pts=sorted(float(p.pts*p.time_base) for p in video.demux(video=0) if p.pts is not None)
 assert len(pts)==count and max(abs(x-i/fps) for i,x in enumerate(pts))<.0001
 assert all(0<=pts[bisect.bisect_left(pts,x)]-x<1/fps+.00001 for x in starts)
report=dict(video=v['duration'],audio=a['duration'],source=length,frames=count,fps=fps,size=[w,h],cues=len(rows),decoded=True)
print(report)
if not preview:Path('verification.json').write_text(json.dumps(report,indent=2))
