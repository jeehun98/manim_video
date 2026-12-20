from build import *
target = ROOT/'exports/gravitational_lensing.mp4'
muxdir = media/'mux'
def ff(*args,**kw):
 return subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-y',*map(str,args)],check=True,**kw)
def stamp(t):
 ms=round(1000*t)
 return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def assemble():
 muxdir.mkdir(exist_ok=True)
 sr=44100
 pcm=ff('-i',audio,'-ar',sr,'-ac',1,'-f','f32le','-',stdout=subprocess.PIPE).stdout
 assert abs(len(pcm)/4/sr-times[-1])<.03
 common=['-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart']
 silent=media/'silent.mp4'
 n=0
 with av.open(str(silent),'w') as out:
  for j,((a,*_),b) in enumerate(zip(parts,ends),1):
   lo,hi=round(30*times[a]),round(30*times[b])
   assert n==lo
   dst=muxdir/file(j).name
   ff('-i',file(j),'-f','f32le','-ar',sr,'-ac',1,'-i','pipe:0','-map','0:v','-map','1:a',*common,dst,input=pcm[lo*(sr//30)*4:hi*(sr//30)*4])
   with av.open(str(dst)) as src:
    st=src.streams.video[0]
    assert st.frames==hi-lo and not st.has_b_frames and len(src.streams.audio)==1
    if j==1:stream=out.add_stream_from_template(st)
    for pkt in src.demux(st):
     if pkt.dts is None:continue
     pkt.pts=pkt.dts=n
     pkt.duration=1
     pkt.time_base=Fraction(1,30)
     pkt.stream=stream
     out.mux(pkt)
     n+=1
    assert n==hi
 print('frames',n,'audio samples',len(pcm)//4,flush=True)
 ff('-i',silent,'-i',audio,'-map','0:v:0','-map','1:a:0',*common,target)
 target.with_suffix('.srt').write_text(''.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n'+ '\n'.join(caps[j])+'\n\n' for j,a,b,s in rows),encoding='utf-8-sig')
if __name__=='__main__':assemble()
