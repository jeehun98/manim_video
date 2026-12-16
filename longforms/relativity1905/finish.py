import subprocess as sp,json,os,math
from pathlib import Path
os.chdir(Path(__file__).parent)
d=json.loads(Path('timing.json').read_text(encoding='utf8'))
cuts=d['cuts'];frames=[round(t*30) for t in cuts]
mp3=Path.home()/'Downloads'/'특수상대성.mp3'
out='특수상대성.mp4'
def probe(path):
 return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
duration=float(probe(mp3)[0]['duration'])
assert abs(duration-cuts[-1])<.002
parts=[];chap=[';FFMETADATA1']
for i,title in enumerate(d['names']):
 file=f'part{i}.mp4'
 v=probe(file)[0]
 assert int(v['nb_frames'])==frames[i+1]-frames[i],i
 parts.append("file '"+file+"'")
 chap.extend(['[CHAPTER]','TIMEBASE=1/1000',f'START={round(cuts[i]*1000)}',f'END={round(cuts[i+1]*1000)}','title='+title])
Path('parts.txt').write_text('\n'.join(parts),encoding='utf8')
Path('chapters.txt').write_text('\n'.join(chap),encoding='utf8')
sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','parts.txt','-i',str(mp3),'-i','chapters.txt','-map','0:v','-map','1:a','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',out],check=True)
v,a=probe(out)[:2]
print(v['duration'],v['nb_frames'],a['duration'],flush=True)
assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',frames[-1])
assert max(abs(float(s['duration'])-duration) for s in [v,a])<1/30
sp.run(['ffmpeg','-v','error','-xerror','-i',out,'-map','0:v','-map','0:a','-f','null','-'],check=True)
assert len(d['rows'])==101 and all(0<=x[0]<x[1]<=duration for x in d['rows'])
assert math.isclose(1/math.sqrt(1-.6**2),1.25) and round(1.4/1.48,3)==.946
Path('verification.json').write_text(json.dumps(dict(frames=frames[-1],video=v['duration'],audio=a['duration'],source=duration,decoded=True,cues=101,chapters=16),indent=2))
