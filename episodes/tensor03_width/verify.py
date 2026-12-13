from pathlib import Path
import json,subprocess as sp
here=Path(__file__).resolve().parent
root=here.parents[1]
v=root/'exports/tensor03.mp4'
t=json.loads((here/'timing.json').read_text(encoding='utf8'))
ends=[3,8,12,15,19,27,32,37,42,49,52,56,63,67,72,75,82,87,94,99,102,108,112,118,127,135,143,153,159,168]
assert [s['end'] for s in t['sentences']]==ends
c=t['captions']
assert c[0][0]==0 and c[-1][1]==5040
assert all(a[1]==b[0] for a,b in zip(c,c[1:]))
assert all(30*s in {b for a,b,_ in c} for s in ends)
assert (here/'captions.srt').read_bytes()==v.with_suffix('.srt').read_bytes()
s,=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',v]))['streams']
assert [s[k] for k in ['width','height','avg_frame_rate','nb_frames','duration']]==[1080,1920,'30/1','5040','168.000000']
sec=[16,26,45,73,79,98,117,129,165]
sel='+'.join(r'eq(n\,%d)'%(i*30) for i in sec)
sp.run(['ffmpeg','-v','error','-xerror','-y','-i',v,'-vf',f'select={sel},scale=270:480,tile=3x3','-frames:v','1',root/'media/tensor03_final.png'],check=True)
sp.run(['ffmpeg','-v','error','-xerror','-i',v,'-f','null','-'],check=True)
print(len(ends),len(c),s['duration'])

