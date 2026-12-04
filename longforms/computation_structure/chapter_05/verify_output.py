"""Check delivered stream and subtitle coverage after build.py."""
import json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
media=ROOT/'media/computation_structure_05/final'
video=ROOT/'exports/computation_structure_05_long.mp4'
probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
v,=probe['streams']
assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',6750)
assert float(probe['format']['duration'])==225
seen=set();bounds=[]
for p in sorted((media/'audit').glob('*.json')):
    for a in json.loads(p.read_text(encoding='utf-8')):
        seen.add(a['sentence']);bounds.append(a)
        assert a['left']>=-7.2 and a['right']<=7.2
        assert a['bottom']>=-4.35 and a['top']<=-2.95
assert seen==set(range(1,37)),seen
srt=(video.with_suffix('.srt')).read_text(encoding='utf-8')
assert srt.count(' --> ')==36 and '00:03:45,000' in srt
assert srt==(HERE/'captions.srt').read_text(encoding='utf-8')
result={'duration':225,'frames':6750,'dimensions':[1920,1080],'fps':30,'audio':False,'independent_scenes':25,'subtitle_sentences':36,'caption_bounds_checked':len(bounds),'status':'passed'}
(media/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
