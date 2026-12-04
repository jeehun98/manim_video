"""Compare decoded final narration with each numbered original at fixed offsets."""
from pathlib import Path
import json,subprocess
import numpy as np
HERE=Path(__file__).resolve().parent
report=json.loads((HERE/'verification.json').read_text(encoding='utf-8'))
def pcm(path):
    # Decode from the beginning: MP3 input seeking can shift the comparison window.
    data=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vn','-ar','16000','-ac','1','-f','f32le','-'])
    return np.frombuffer(data,dtype='<f4')
checks=[]
final=pcm(report['output'])
for chapter in report['chapters']:
    original=pcm(chapter['audio'])
    for local in [1.,chapter['source_video_duration']-4.]:
        start=round(local*16000);target=round((chapter['start_seconds']+local)*16000)
        a=original[start:start+48000]
        b=final[target:target+48000]
        n=min(len(a),len(b));a=a[:n];b=b[:n]
        correlation=float(np.corrcoef(a,b)[0,1])
        assert correlation>.98,(chapter['number'],local,correlation)
        checks.append(dict(chapter=chapter['number'],local_seconds=local,correlation=correlation))
(HERE/'audio_alignment.json').write_text(json.dumps({'status':'passed','checks':checks},indent=2),encoding='utf-8')
print('20 decoded narration windows match numbered originals at exact chapter offsets')
