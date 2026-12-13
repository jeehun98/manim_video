from pathlib import Path
import json, subprocess as sp
d=Path(__file__).parent
v=d.parents[1]/'exports/tensor01.mp4'
data=json.loads((d/'timing.json').read_text(encoding='utf8'))
c=data['captions']
assert [r['end'] for r in data['sentences']]==[4,10,12,21,28,32,38,48,52,57,65,74,78,85,93,97,107,114,120,128,132,145,155,162,168,178]
assert c[0][0]==0 and c[-1][1]==5340 and all(i[1]==j[0] for i,j in zip(c,c[1:]))
assert all(30*r['end'] in [i[1] for i in c] for r in data['sentences'])
assert (d/'captions.srt').read_bytes()==v.with_suffix('.srt').read_bytes()
s=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',v]))['streams'][0]
print(s['width'],s['height'],s['duration'],s['nb_frames'],s['avg_frame_rate'])
assert [s[k] for k in ['width','height','nb_frames','avg_frame_rate']]==[1080,1920,'5340','30/1']
sp.run(['ffmpeg','-v','error','-xerror','-y','-i',v,'-vf',r'select=eq(n\,1660)+eq(n\,2840)+eq(n\,3860)+eq(n\,4720)+eq(n\,5310),scale=216:384,tile=5x1','-frames:v','1',d.parents[1]/'media/tensor01_end.png'],check=True)
