import json,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
root=D.parents[2]
p=root/'exports/quantum14.mp4'
data=json.loads((D/'timing.json').read_text('utf8'))
rows=data['sentences'];caps=data['captions']
assert [r['end'] for r in rows]==[6,7,12,18,22,31,36,41,44,47,53,57,61,65,69,75,80,83,87,93,98,102,107,111,116,122,128,132,133,137,145,151,153,161,170]
def stamp(f):return f'00:{f//1800:02}:{f//30%60:02},{round(f%30*1000/30):03}'
last=0;expected=''
for i,(a,b,s) in enumerate(caps,1):
 assert last==a<b and len(s.splitlines())<=2
 expected+=f'{i}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n';last=b
assert last==5100 and expected==p.with_suffix('.srt').read_text('utf8')==(D/'captions.srt').read_text('utf8')
for r in rows:
 c=[v for v in caps if r['start']*30<=v[0]<r['end']*30]
 assert c[0][0]==r['start']*30 and c[-1][1]==r['end']*30
 assert ' '.join(v[2].replace('\n',' ') for v in c)==r['text'].replace('퍼센트','%')
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',p]))
v,=info['streams']
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),float(v['duration']))==(1080,1920,'30/1',5100,170)
print(len(rows),len(caps),v['nb_frames'],v['duration'],flush=True)
subprocess.run(['ffmpeg','-v','error','-xerror','-i',p,'-vf',r'select=eq(n\,1170)+eq(n\,2220)+eq(n\,2910)+eq(n\,4170)+eq(n\,4710)+eq(n\,5020),scale=270:480,tile=3x2','-y',root/'media/quantum14/verified.png'],check=True)
print('Full decode OK')
