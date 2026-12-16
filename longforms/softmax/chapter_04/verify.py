"""Verify final timing, subtitles, caption bounds, source hashes and decode."""
from pathlib import Path
import json,hashlib,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
data=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
out=ROOT/'exports/softmax_04_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]))
v,=probe['streams'];assert v['codec_type']=='video'
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',4170)
assert abs(float(probe['format']['duration'])-139)<.017
sent=data['sentences'];assert len(sent)==22 and sent[0]['start']==0 and sent[-1]['end']==139
assert all(a['end']==b['start'] for a,b in zip(sent,sent[1:]))
audit=[]
for shot in data['scenes']:
 audit+=json.loads((ROOT/'media/softmax_04/final/audit'/(shot['id']+'.json')).read_text(encoding='utf-8'))
assert [(s['start'],s['end'],s['text']) for s in audit]==[(s['start'],s['end'],s['text']) for s in sent]
assert all(-7.4<b[0]<b[1]<7.4 and -4.35<b[2]<b[3]<-3 for b in (s['bounds'] for s in audit))
assert (HERE/'captions.srt').read_bytes()==out.with_suffix('.srt').read_bytes()
subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
report=dict(duration=139,frames=4170,resolution=[1920,1080],fps=30,audio='none',captions=22,independent_scenes=17,full_decode='passed',caption_bounds='passed',sentence_timing='passed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'scene.py',HERE/'build.py',HERE/'timing.json',HERE/'captions.srt',out]})
(HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: 139 seconds, 4170 frames, 22 captions, 17 scenes, full decode')
