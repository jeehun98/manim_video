from scene import *
from scipy.signal import correlate
from fractions import Fraction

def waveform(file):
 return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-i',str(file),'-vn','-ac','1','-ar','8000','-f','f32le','-']),dtype='<f4')

def verify():
 target=ex/'inverse02.mp4'
 data={'cues':len(cues)}
 for mode in [-1,0,1,2]:
  assert all(delta(x,mode)==0 for x in [0,1,2])
 assert np.allclose([45+delta(3,m) for m in [-1,0,1,2]],[37.8,45,52.2,45])
 assert [80+delta(4,m) for m in [0,2]]==[80,92]
 for ax in np.linspace(-.8,.8,21):
  x,y=lenspoint(ax,.1)
  assert np.allclose(np.array([x,y])*(1-1/(x*x+y*y)),[offset*cos(ang)+ax*radius,offset*sin(ang)+.1*radius])
 for sec in np.linspace(ts[35],end,220):
  k=phase(sec)
  assert np.isclose(hypot(207*cos(k),207*sin(k)),207)
 data['predictions_4s_m']=[80+delta(4,m) for m in [0,2]]
 data['restored_pixel_average_error']=float(np.abs(restored[:,:,:3].astype('float32')-cv2.resize(photo,(512,512))[:,:,:3]).mean())
 assert data['restored_pixel_average_error']<6
 captions=(ex/'inverse02.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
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
  assert (v.width,v.height,v.average_rate,v.frames)==(1080,1920,30,5330)
  assert a.start_time==v.start_time==0
  data.update(video_sec=float(v.duration*v.time_base),audio_sec=float(a.duration*a.time_base),codec=a.codec_context.name,frames=v.frames,bytes=target.stat().st_size)
  assert abs(data['audio_sec']-end)<.002 and data['codec']=='aac'
  picks=[2.8,12.5,13.8,18.9,20.8,24.85,25.95,28.9,30.94,31.7,34.8,35.8,36.9,37.5,37.95,38.85]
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
 for sec in [0,18,36,51,66,79,94,108,125,140,151,164,171]:
  p=x[sec*8000:(sec+6)*8000];q=y[sec*8000:(sec+6)*8000]
  r=correlate(q,p,method='fft');lag=int(r.argmax())+1-len(p)
  score=float(r.max()/(np.linalg.norm(p)*np.linalg.norm(q)))
  assert abs(lag)<=8 and score>.98
  sync.append([sec,lag/8,round(score,6)])
 data['audio_sec_lag_ms_correlation']=sync
 (work/'verification.json').write_text(json.dumps(data,indent=2),encoding='utf8')
 print(data)
if __name__=='__main__':verify()
