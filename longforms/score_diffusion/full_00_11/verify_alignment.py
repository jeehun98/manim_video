"""Verify the delivered audio against the twelve original MP3s and picture chapter starts."""
from pathlib import Path
import json,subprocess
import numpy as np
from scipy.signal import correlate
P=Path(__file__).resolve().parent;ROOT=P.parents[2]
r=json.loads((P/'verification.json').read_text(encoding='utf-8'));final=Path(r['output']);RATE=12000

def pcm(path):
 b=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-ac','1','-ar',str(RATE),'-f','s16le','-'])
 return np.frombuffer(b,dtype='<i2').astype(np.float64)
full=pcm(final);checks=[]
for c in r['chapters']:
 ref=pcm(c['audio']);start=round(c['start_seconds']*RATE);n=len(ref)
 for label,at in [('start',.35),('middle',n/RATE/2),('end',max(.35,n/RATE-4))]:
  lo=round(at*RATE);count=min(3*RATE,n-lo);x=ref[lo:lo+count]
  if np.linalg.norm(x)<1:continue
  margin=300;offset=start+lo
  if offset<margin:margin=offset
  y=full[offset-margin:offset+count+margin]
  scores=correlate(y,x,mode='valid',method='fft');lag=int(np.argmax(scores))-margin
  aligned=y[margin+lag:margin+lag+count]
  corr=float(np.dot(x,aligned)/(np.linalg.norm(x)*np.linalg.norm(aligned)))
  assert corr>.99,(c['number'],label,corr)
  assert abs(lag)<=12,(c['number'],label,lag) # <= 1 ms at 12 kHz
  checks.append(dict(chapter=c['number'],window=label,correlation=corr,lag_ms=lag/RATE*1000))
 # Check both the first and original final pictures after concatenation.
 for frame,kind in [(0,'start'),(c['source_video_frames']-1,'last_original')]:
  def picture(path,frame):
   raw=subprocess.check_output(['ffmpeg','-v','error','-ss',f'{max(0,frame/30-.00001):.8f}','-i',str(path),'-vf','scale=160:90,format=gray','-frames:v','1','-f','rawvideo','-'])
   return np.frombuffer(raw,dtype=np.uint8).astype(float)
  source=picture(c['video'],frame);actual=picture(final,round(c['start_seconds']*30)+frame)
  assert source.size==actual.size==14400
  mae=float(np.mean(abs(source-actual)));assert mae<3,(c['number'],kind,mae)
  checks.append(dict(chapter=c['number'],picture=kind,mean_absolute_error=mae))
result=dict(status='passed',audio_windows=sum('window' in q for q in checks),picture_checks=sum('picture' in q for q in checks),checks=checks)
(P/'alignment_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS: original MP3 alignment within 1 ms, correlation > .99; chapter first/last pictures matched.')
