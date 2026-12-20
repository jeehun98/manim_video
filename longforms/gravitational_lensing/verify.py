from assemble import *
from scipy.signal import correlate
def waveform(file):
 return np.frombuffer(ff('-i',file,'-vn','-ac','1','-ar','8000','-f','f32le','-',stdout=subprocess.PIPE).stdout,dtype='<f4')
def verify():
 result={}
 with av.open(str(target)) as src:
  v=src.streams.video[0];a=src.streams.audio[0]
  assert v.width==1920 and v.height==1080 and v.average_rate==30
  assert v.frames==28080 and a.codec_context.name=='aac'
  assert v.start_time==a.start_time==0
  result.update(frames=v.frames,fps=int(v.average_rate),audio_sec=float(a.duration*a.time_base),video_sec=float(v.duration*v.time_base),size_bytes=target.stat().st_size)
  assert abs(result['audio_sec']-times[-1])<.025
  picks=[2,16,31,38,46,65,96,108,122,138,154,168,175,180,192]
  frames=[round(30*ler(times[j],times[j+1],.78)) for j in picks]
  cm=Image.new('RGB',(3*448,252*5))
  v.thread_type='AUTO'
  for k,fr in enumerate(src.decode(v)):
   assert fr.pts*fr.time_base==Fraction(k,30) and not fr.is_corrupt,k
   if k in frames:
    idx=frames.index(k)
    cm.paste(fr.to_image().resize((448,252)),(idx%3*448,idx//3*252))
  assert k+1==28080
  cm.save(media/'final.jpg',quality=96)
 print('decoded',result,flush=True)
 subs=target.with_suffix('.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
 assert len(subs)==len(rows)==192
 for (j,lo,hi,text),sub in zip(rows,subs):
  assert sub.splitlines()==[str(j),stamp(lo)+' --> '+stamp(hi),*caps[j]]
  assert 1<=len(caps[j])<=2
 result['cues']=len(rows)
 result['max_frame_rounding_ms']=max(abs(round(t*30)/30-t) for t in times)*1000
 result['max_line_px']=max(font(40,0).getlength(line) for sub in caps for line in sub)
 x,y=waveform(audio),waveform(target)
 assert abs(len(x)-len(y))<220
 sync=[]
 for t in [0,57,155,293,430,563,687,811,928]:
  p=x[t*8000:(t+7)*8000];q=y[t*8000:(t+7)*8000]
  r=correlate(q,p,method='fft')
  lag=int(np.argmax(r)-len(p)+1)
  score=float(r.max()/(np.linalg.norm(p)*np.linalg.norm(q)))
  sync.append([t,lag/8,round(score,6)])
  assert abs(lag)<=8 and score>.975,(t,lag,score)
 result['audio_check_sec_lag_ms_correlation']=sync
 z=np.exp(1j*np.linspace(0,6.28,130))*np.linspace(.15,3,130)
 assert np.max(abs(F(z)-F(-inv(z))))<1.e-12
 assert np.max(abs(F(z/abs(z))))<1.e-12
 h=1e-6
 dx=(F(z+h)-F(z-h))/(2*h);dy=(F(z+1j*h)-F(z-1j*h))/(2*h)
 assert np.allclose((dx.conjugate()*dy).imag,1-abs(z)**-4,atol=1.e-7)
 assert F(2.)==F(-.5)==1.5 and abs((1-.5**-4)/(1-2.**-4))==16
 result['math_checks']=['paired images','unit circle','Jacobian','local ratio 16']
 print(result,flush=True)
 (media/'verification.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':verify()
