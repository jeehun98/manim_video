"""Verify delivered portrait video, exact sentence timing, layout ordering and source hashes."""
from pathlib import Path
import json,hashlib,subprocess
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
data=json.loads((HERE/'timing.json').read_text(encoding='utf-8'));out=ROOT/'exports/softmax01.mp4'
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]));v,=info['streams']
assert (v['codec_type'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('video',1080,1920,'30/1',4980)
assert abs(float(info['format']['duration'])-166)<.017
sent=data['sentences'];assert len(sent)==21 and sent[0]['start']==0 and sent[-1]['end']==166
assert all(a['end']==b['start'] for a,b in zip(sent,sent[1:]))
actual=[];layouts=[]
for row in data['scenes']:
 a=json.loads((ROOT/'media/softmax01/final/audit'/(row['id']+'.json')).read_text(encoding='utf-8'));actual+=a['captions'];layout=a['layout']
 main=[e['bounds'] for e in layout if e['section']=='main'];eq,=[e['bounds'] for e in layout if e['section']=='equation'];result,=[e['bounds'] for e in layout if e['section']=='result']
 assert min(b[2] for b in main)>eq[3]+.1,(row['id'],main,eq)
 assert eq[2]>result[3]+.1 and result[2]>-4.25
 assert all(-4.05<b[0]<b[1]<3.65 and -1.05<b[2]<b[3]<5.65 for b in main)
 layouts.append(dict(scene=row['id'],main_above_equation_above_result=True))
assert [(s['start'],s['end'],s['text']) for s in actual]==[(s['start'],s['end'],s['text']) for s in sent]
assert all(-3.9<b[0]<b[1]<3.5 and -7<b[2]<b[3]<-4.5 for b in (s['bounds'] for s in actual))
assert (HERE/'captions.srt').read_bytes()==out.with_suffix('.srt').read_bytes()
assert json.loads((HERE/'math_verification.json').read_text())['passed']
report=dict(duration=166,frames=4980,resolution=[1080,1920],fps=30,audio='none',sentences=21,scenes=21,full_decode='passed by build.py before final installation',caption_bounds='passed',layout_order='main visual, equation, result, caption',layout_checks=layouts,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'scene.py',HERE/'timing.json',HERE/'captions.srt',HERE/'build.py',out]})
(HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: 166s, 4980 frames, 21 captions, 21 scenes; visual/equation/result/caption order and caption bounds')
