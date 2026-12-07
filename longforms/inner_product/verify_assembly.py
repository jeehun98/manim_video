"""Verify decoded narration alignment, complete duration, chapter boundaries and full decode."""
from pathlib import Path
import json,subprocess,hashlib
import numpy as np
from scipy.signal import correlate
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def decode(p):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a:0','-ac','1','-ar','16000','-f','f32le','-']),dtype=np.float32)
def main():
 p=HERE/'assembly_verification.json';d=json.loads(p.read_text(encoding='utf-8'));out=Path(d['output'])
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(out)]))
 v=next(s for s in info['streams'] if s['codec_type']=='video');a=next(s for s in info['streams'] if s['codec_type']=='audio')
 assert int(v['nb_frames'])==d['frames']
 assert (v['width'],v['height'],v['avg_frame_rate'])==(1920,1080,'30/1')
 assert abs(float(info['format']['duration'])-d['duration'])<.034
 assert abs(float(v.get('start_time',0)))<.001
 assert abs(float(a.get('start_time',0)))<.001
 assert len(info['chapters'])==10
 full=decode(out);checks=[]
 for r in d['chapters']:
  source=decode(r['audio']);local=[]
  # Independent alignment checks near the beginning, middle, and end of every narration.
  for ratio in [0,.5,1]:
   begin=int(max(0,min(len(source)-32000,ratio*(len(source)-32000))))
   ref=source[begin:begin+32000]
   pos=round(r['start']*16000)+begin;lo=max(0,pos-800);hi=min(len(full),pos+len(ref)+800)
   segment=full[lo:hi];scores=correlate(segment,ref,mode='valid',method='fft')
   best=int(np.argmax(scores));candidate=segment[best:best+len(ref)]
   lag=lo+best-pos
   corr=float(np.dot(ref,candidate)/(np.linalg.norm(ref)*np.linalg.norm(candidate)))
   assert abs(lag)<=32,(r['chapter'],ratio,lag)
   assert corr>.985,(r['chapter'],ratio,corr)
   local.append(dict(position=ratio,lag_samples_16000=lag,correlation=corr))
  checks.append(dict(chapter=r['chapter'],checks=local))
  assert abs(float(info['chapters'][r['chapter']]['start_time'])-r['start'])<.001
 # Compare decoded image content at each chapter start after the mux/concat.
 def frame(path,t):
  return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(path),'-frames:v','1','-vf','scale=320:180','-pix_fmt','gray','-f','rawvideo','-']),dtype=np.uint8).astype(float)
 visual=[]
 for r in d['chapters']:
  ref=frame(r['video'],1);joined=frame(out,r['start']+1)
  assert len(ref)==len(joined)==320*180
  mae=float(np.mean(np.abs(ref-joined)));assert mae<3,(r['chapter'],mae)
  visual.append(dict(chapter=r['chapter'],mean_absolute_pixel_error=mae))
 d['chapter_image_checks']=visual
 subprocess.run(['ffmpeg','-v','error','-i',str(out),'-f','null','-'],check=True)
 d.update(full_decode='passed',decoded_audio_alignment=checks,chapter_boundaries='passed',final_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),assembly_source_sha256=hashlib.sha256((HERE/'assemble.py').read_bytes()).hexdigest())
 p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f"Verified {d['duration']:.3f}s, {d['frames']} frames, 10 chapters, 30 audio alignment checks",flush=True)
if __name__=='__main__':main()
