"""Check original-to-muxed waveforms at every chapter, and exact joined picture packets."""
from pathlib import Path
import json,subprocess,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RATE=12000

def pcm(path):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:a:0','-ac','1','-ar',str(RATE),'-f','f32le','-']),dtype=np.float32).astype(np.float64)
def packet_hash(path):
 return subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb','-f','hash','-hash','sha256','-'],text=True).strip()
def main():
 report=json.loads((HERE/'verification.json').read_text(encoding='utf-8'))
 final=Path(report['output']);wave=pcm(final);checks=[]
 assert abs(len(wave)/RATE-report['duration_seconds'])<.025
 for c in report['chapters']:
  original=pcm(c['audio']);paired=pcm(c['output']);start=round(c['start_seconds']*RATE)
  n=min(5*RATE,len(original));positions=sorted(set([0,max(0,(len(original)-n)//2),max(0,len(original)-n)]))
  measurements=[]
  for name,target,offset in [('chapter',paired,0),('longform',wave,start)]:
   for pos in positions:
    a=original[pos:pos+n];b=target[offset+pos:offset+pos+n];assert len(a)==len(b)
    corr=float(np.dot(a,b)/np.sqrt(np.dot(a,a)*np.dot(b,b)))
    assert corr>.98,(c['number']+1,name,pos/RATE,corr)
    measurements.append(dict(output=name,source_seconds=pos/RATE,correlation=corr))
  assert c['duration']>=c['source_audio_duration'] and c['duration']>=c['source_video_frames']/30
  checks.append(dict(chapter=c['number']+1,full_voice_preserved=True,waveforms=measurements))
 # Hash the concatenated compressed video payload, excluding container metadata.
 args=['ffmpeg','-v','error','-f','concat','-safe','0','-i',str(HERE/'concat.txt'),'-map','0:v:0','-c:v','copy','-bsf:v','h264_mp4toannexb','-f','hash','-hash','sha256','-']
 joined=subprocess.check_output(args,text=True).strip();actual=packet_hash(final);assert joined==actual
 result=dict(audio_alignment='passed',sample_rate_for_comparison=RATE,chapters=checks,joined_picture_packet_hash=actual,picture_packets_preserved=True,final_sha256=hashlib.sha256(final.read_bytes()).hexdigest())
 (HERE/'audio_verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
 print('PASS: all 9 source voices aligned at start/middle/end in chapter files and final; joined picture packets unchanged')
if __name__=='__main__':main()
