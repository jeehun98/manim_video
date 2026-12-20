from scene import *
from scipy.signal import correlate
from fractions import Fraction

def waveform(file):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(file),'-vn','-ac','1','-ar','8000','-f','f32le','-']),dtype='<f4')

def verify():
 target=ex/'lens01.mp4'
 data={'cues':len(cues)}
 for t in np.linspace(0,1,51):
  g=3**(1-t)
  a=(g+1/g)/4;b=(g-1/g)/4
  assert np.isclose(a*a-b*b,.25)
 assert np.isclose(4/3*12,16)
 for det in (.01,.04,.1,.25,.84):
  r=(1-det)**(-.25)
  assert np.isclose(1-roots(r-1/r)[0]**-4,det)
 flux=[sky(500,755,866,199,.57,s,True,True) for s in (.81,.36,0)]
 assert 1<flux[0]<flux[1]<flux[2]
 data['total_flux_ratios']=flux
 captions=(ex/'lens01.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
 assert len(captions)==len(cues)
 for (j,a,b,s),sub in zip(cues,captions):
  n,tsub,*words=sub.splitlines()
  assert n==str(j) and tsub==stamps[j-1] and words==lines[j]
  assert round(b*30)>round(a*30)
  assert all(55<=501-width(w)/2 and 501+width(w)/2<=950 for w in words)
 data['max_caption_width']=max(width(l) for item in lines for l in item)
 data['max_rounding_ms']=max(abs(round(x*30)/30-x)*1000 for x in ts)
 data['samples']=[]
 with av.open(str(target)) as src:
  v=src.streams.video[0];a=src.streams.audio[0]
  assert (v.width,v.height,v.average_rate,v.frames)==(1080,1920,30,5127)
  assert a.start_time==v.start_time==0
  data.update(video_sec=float(v.duration*v.time_base),audio_sec=float(a.duration*a.time_base),codec=a.codec_context.name,frames=v.frames,bytes=target.stat().st_size)
  assert abs(data['audio_sec']-end)<.002 and data['codec']=='aac'
  picks=[2.98,5.42,8.85,10.9,13.94,15.49,17.67,18.96,21.47,23.69,24.89,26.87,28.96,29.89,31.91,35.6]
  keys=[round(ler(ts[int(p)],ts[int(p)+1],p-int(p))*30) for p in picks]
  sheet=Image.new('RGB',(4*234,4*416))
  v.thread_type='AUTO'
  for idx,fr in enumerate(src.decode(v)):
   assert not fr.is_corrupt and fr.pts*fr.time_base==Fraction(idx,30)
   if idx in keys:
    m=keys.index(idx)
    sheet.paste(fr.to_image().resize((234,416)),(234*(m%4),416*(m//4)))
    frame((idx+.5)/30)
    err=np.abs(fr.to_ndarray(format='bgr24').astype('int16')-buf[:,:,:3]).mean()
    assert err<5,(idx,err)
    data['samples'].append([idx,round(err,3)])
  assert idx+1==frames and len(data['samples'])==len(picks)
  sheet.save(work/'final.jpg',quality=96)
 x,y=map(waveform,[audio,target]);assert abs(len(x)-len(y))<200
 sync=[]
 for sec in [0,18,36,51,66,79,94,108,125,140,151,164]:
  p=x[sec*8000:(sec+6)*8000];q=y[sec*8000:(sec+6)*8000]
  r=correlate(q,p,method='fft');lag=int(r.argmax())+1-len(p)
  score=float(r.max()/(np.linalg.norm(p)*np.linalg.norm(q)))
  assert abs(lag)<=8 and score>.98
  sync.append([sec,lag/8,round(score,6)])
 data['audio_sec_lag_ms_correlation']=sync
 (work/'verification.json').write_text(json.dumps(data,indent=2),encoding='utf8')
 print(data)
if __name__=='__main__':verify()
