import av,subprocess,json,os,sys,itertools,re
import numpy as np
from PIL import Image,ImageFont
from pathlib import Path
os.chdir(Path(__file__).parent)
def read(file):return Path(file).read_text(encoding='utf8')
data=json.loads(read('timing.json'));cuts=data['cuts'];rows=data['rows']
subs=json.loads(read('subs.json'))
def shot(times,final=False):
 out=Image.new('RGB',(1440,270*((len(times)+2)//3)))
 for i,t in enumerate(times):
  n=sum(a<=t for a in cuts)-1
  with av.open('swap.mp4' if final else f'part{n}.mp4') as c:
   st=c.streams.video[0];p=int(round((t-(0 if final else cuts[n]))*30)/30/st.time_base)
   c.seek(p,stream=st)
   frame=next(f for f in c.decode(st) if f.pts>=p)
   out.paste(frame.reformat(width=480,height=270).to_image(),(i%3*480,i//3*270))
 out.save('qc.jpg',quality=95)
if sys.argv[1:]:shot(list(map(float,sys.argv[1:])));quit()
raw=[s for s in read('NARRATION_TIMELINE.txt').strip().splitlines() if s.strip()]
assert [r['text'] for r in rows]==raw[::2] and [r['end'] for r in rows]==list(map(int,raw[1::2]))
assert subs[0][0]==0 and subs[-1][1]==560000 and all(a[1]==b[0] for a,b in zip(subs,subs[1:]))
for r in rows:
 ss=[s for s in subs if r['start']*1000<=s[0]<r['end']*1000]
 assert ss[0][0]==r['start']*1000 and ss[-1][1]==r['end']*1000 and ' '.join(s[2] for s in ss)==r['text']
def parse(s):
 h,m,t,u=map(int,re.split('[:,]',s));return ((h*60+m)*60+t)*1000+u
for j,block in enumerate(read('swap.srt').strip().split('\n\n')):
 num,span,s=block.splitlines();assert [*map(parse,span.split(' --> ')),s]==subs[j]
assert j+1==len(subs)
for a in np.linspace(0,np.pi/2,1801):
 c,s=np.cos(a),np.sin(a);u=np.array([[c,-s],[s,c]]);v=s*s
 T=np.array([[1-v,v],[v,1-v]])
 assert np.allclose(T,u*u) and np.allclose(u.T@u,np.eye(2))
 assert np.isclose(np.linalg.det(T),1-2*v) and np.isclose(np.linalg.det(u),1)
 assert np.isclose(.5*sum(abs(T[:,0]-T[:,1])),abs(np.cos(2*a)))
 assert np.isclose(.5*sum(abs(np.linalg.eigvalsh(u@np.diag([1,-1])@u.T))),1)
assert np.allclose(np.linalg.inv([[.75,.25],[.25,.75]]),[[1.5,-.5],[-.5,1.5]])
assert len(set(itertools.permutations(range(3))))==6
parts=[]
for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
 p=f'part{i}.mp4'
 with av.open(p) as c:
  st=c.streams.video[0];assert st.frames==(b-a)*30 and st.average_rate==30
 parts.append("file '"+p+"'")
Path('parts.txt').write_text('\n'.join(parts))
subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i','parts.txt','-c','copy','-movflags','+faststart','swap.mp4'],check=True)
with av.open('swap.mp4') as c:
 st=c.streams.video[0];assert (st.width,st.height,st.average_rate,st.frames)==(1920,1080,30,16800)
 assert st.duration*st.time_base==560 and not c.streams.audio
 st.thread_type='AUTO'
 diffs={}
 for j,frame in enumerate(c.decode(st)):
  assert frame.pts*st.time_base*30==j and not frame.is_corrupt
  if j+1 in [30*a for a in cuts]:prev=frame.reformat(width=320,height=180,format='gray').to_ndarray().astype(float)[25:149]
  if j and j in [30*a for a in cuts]:
   diffs[j//30]=round(float(abs(prev-frame.reformat(width=320,height=180,format='gray').to_ndarray()[25:149]).mean()),3)
 assert j==16799
report=dict(frames=j+1,seconds=560,fps=30,size=[1920,1080],audio=False,sentences=len(rows),subtitles=len(subs),min_caption_ms=min(b-a for a,b,s in subs),comparison_samples=1801,boundary_mean_absolute_luma_difference=diffs)
print(report);Path('verification.json').write_text(json.dumps(report,indent=2))
shot([4.8,51,75,135,156,205,242,266,294,340,391,411,427,443,467,482,531,559],True)
