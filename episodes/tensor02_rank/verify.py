from pathlib import Path
import json,subprocess as sp
here=Path(__file__).resolve().parent
root=here.parents[1]
v=root/'exports/tensor02.mp4'
t=json.loads((here/'timing.json').read_text(encoding='utf8'))
ends=[5,11,17,23,27,34,44,51,53,58,66,72,76,82,91,94,99,104,108,114,118,122,128,136,141,151,158]
assert [s['end'] for s in t['sentences']]==ends
c=t['captions']
assert c[0][0]==0 and c[-1][1]==4740
assert all(a[1]==b[0] for a,b in zip(c,c[1:]))
assert all(30*s in {b for a,b,_ in c} for s in ends)
assert (here/'captions.srt').read_bytes()==v.with_suffix('.srt').read_bytes()
s,=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',v]))['streams']
assert [s[k] for k in ['width','height','avg_frame_rate','nb_frames','duration']]==[1080,1920,'30/1','4740','158.000000']
sec=[20,31,42,54,61,90,100,116,156]
sel='+'.join(r'eq(n\,%d)'%(i*30) for i in sec)
sp.run(['ffmpeg','-v','error','-xerror','-y','-i',v,'-vf',f'select={sel},scale=270:480,tile=3x3','-frames:v','1',root/'media/tensor02_final.png'],check=True)
sp.run(['ffmpeg','-v','error','-xerror','-i',v,'-f','null','-'],check=True)
print(len(ends),len(c),s['duration'])
