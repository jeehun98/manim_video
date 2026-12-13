from pathlib import Path
import subprocess as sp,json,re
d=Path(__file__).parent
root=d.parents[1];video=root/'exports/tensor01r.mp4'
data=json.loads((d/'timing.json').read_text(encoding='utf8'))
sent=data['sentences'];caps=data['captions']
assert [s['end'] for s in sent]==[5,10,16,22,26,37,40,46,51,57,63,74,78,82,88,93,99,104,112,120,126,133,143,148,152,158,165,171]
assert caps[0][0]==0 and caps[-1][1]==5130 and all(a[1]==b[0] for a,b in zip(caps,caps[1:]))
for s in sent:
 assert s['text']==' '.join(t for a,b,t in caps if a>=s['start']*30 and b<=s['end']*30)
assert (d/'captions.srt').read_bytes()==video.with_suffix('.srt').read_bytes()
info=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',video]))['streams'][0]
assert [info[k] for k in ['width','height','avg_frame_rate','nb_frames','duration']]==[1080,1920,'30/1','5130','171.000000']
print(len(sent),len(caps),info['duration'])
sel='+'.join('eq(n\\,%d)'%i for i in [120,1100,1740,2180,2650,3270,4320,4875,5129])
sp.run(['ffmpeg','-v','error','-xerror','-y','-i',video,'-vf',f'select={sel},scale=270:480,tile=3x3','-frames:v','1',root/'media/tensor01r_final.png'],check=True)
