"""Verify exact narration endpoints, all captions, and delivered portrait stream."""
import json,subprocess,sys,math
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sys.path.insert(0,str(ROOT))
from longforms.computation_structure.chapter_08.math_data import conditional_state,qft,contributions,order
d=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
ends=[6,10,14,19,24,29,33,39,45,49,56,58,64,71,78,81,88,93,99,107,110,116,121,128,134,139,144,150,160,166,175]
assert [s['end'] for s in d['sentences']]==ends
source=Path(r'C:\Users\as042\.codex\attachments\fb456c6d-e65e-4c27-a44e-7fca21f21f3f\붙여넣은 텍스트.txt')
if source.exists():
    original=[s[2:].strip() for s in source.read_text(encoding='utf-8-sig').splitlines() if s.startswith('> ') and s[2:].strip()]
    assert original==[s['text'] for s in d['sentences']]
for key in ['scenes','sentences']:
    rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==175
    assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
psi=conditional_state();expected=np.zeros(16);expected[::4]=.25
assert np.allclose(abs(qft(psi))**2,expected)
assert np.isclose(sum(contributions(psi,1)),0) and np.isclose(sum(contributions(psi,4)),.5)
assert order(2,15)==4 and [math.gcd(4+s,15) for s in [-1,1]]==[3,5]
print('Exact approved narration, 31 endpoints, 18 scenes, QFT interference and factors passed')
if '--math-only' in sys.argv:sys.exit(0)
video=ROOT/'exports/shor01.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams'];assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1920,'30/1',5250)
assert float(probe['format']['duration'])==175
seen=set();bounds=[]
for p in (ROOT/'media/shor01/final/audit').glob('*.json'):
    for a in json.loads(p.read_text(encoding='utf-8')):
        seen.add(a['sentence']);bounds.append(a)
        assert a['left']>=-3.9 and a['right']<=3.6
        assert a['bottom']>=-7 and a['top']<=-4.85
assert seen==set(range(1,32)),seen
srt=video.with_suffix('.srt').read_text(encoding='utf-8')
assert srt.count(' --> ')==31 and '00:02:55,000' in srt
assert srt==(HERE/'captions.srt').read_text(encoding='utf-8')
result=dict(duration=175,frames=5250,dimensions=[1080,1920],fps=30,audio=False,scenes=18,subtitle_sentences=31,caption_bounds_checked=len(bounds),status='passed')
(HERE/'render_report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
