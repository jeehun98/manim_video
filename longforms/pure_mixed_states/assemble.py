from pathlib import Path
import subprocess as sp,json,av,os
os.chdir(Path(__file__).parent)
data=json.loads(Path('timing.json').read_text(encoding='utf8'))
frames=[round(t*30) for t in data['cuts']]
audio='../../exports/순수_혼합.mp3'
out='../../exports/순수_혼합_롱폼.mp4'
def ff(*args):
 sp.run(['ffmpeg','-v','error','-xerror','-y',*args],check=True)
playlist=[]
for i,(a,b) in enumerate(zip(frames,frames[1:])):
 d=Path(f'scenes/{i:02}');v=d/'video.mp4';m=d/'final.mp4'
 with av.open(str(v)) as f:
  s=f.streams.video[0]
  assert (s.width,s.height,s.frames,s.average_rate)==(1920,1080,b-a,30),i
  assert v.stat().st_size>250000,i
 if not m.exists() or m.stat().st_mtime<max(v.stat().st_mtime,Path(audio).stat().st_mtime):
  ff('-i',v,'-ss',str(a/30),'-t',str((b-a)/30),'-i',audio,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k',m)
 playlist.append(f"file '{v.as_posix()}'\nduration {(b-a)/30:.9f}")
Path('parts.txt').write_text('\n'.join(playlist))
# Encode the uninterrupted narration once, avoiding per-scene AAC priming.
ff('-f','concat','-safe','0','-i','parts.txt','-i',audio,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',out)
with av.open(out) as f:
 v=f.streams.video[0];a=f.streams.audio[0]
 print(v.frames,v.average_rate,v.width,v.height,float(v.duration*v.time_base),float(a.duration*a.time_base),flush=True)
 assert v.frames==frames[-1] and v.average_rate==30 and abs(a.duration*a.time_base-v.duration*v.time_base)<1/30
ff('-i',out,'-map','0:v','-map','0:a','-f','null','-')
