from film import *
import film as m
from bisect import bisect_right
def frame(t):
 clock.set_value(t);m.T=clock.get_value()
 i=m.i=bisect_right(times,t)-1
 m.u=(t-times[i])/(times[i+1]-times[i])
 idx=bisect_right([p[0] for p in parts],i)-1
 ink(B);c.paint()
 sections=[(1,'sky'),(12,'inverse'),(24,'line'),(36,'gridview'),(55,'symmetry'),(73,'rootsview'),(91,'preimage'),(103,'zoom'),(110,'rates'),(119,'matrix'),(127,'kernel'),(134,'flip'),(142,'critical'),(146,'area'),(157,'finite'),(160,'compose'),(166,'disk'),(178,'galaxy'),(182,'end')]
 n=bisect_right([j for j,name in sections],i)-1
 j,name=sections[n];v=ease((t-times[j])/.42)
 if n and v<1:
  oldi,oldu=m.i,m.u
  m.i=j-1;m.u=1
  group(getattr(m,sections[n-1][1]),1-v)
  m.i=oldi;m.u=oldu
 group(getattr(m,name),v if n else 1)
 txt(79,57,'중력렌즈의 수학',33,X,left=True)
 txt(1840-font(32,0).getlength(parts[idx][2]),57,parts[idx][2],32,M,left=True)
 ln((79,96),(1841,96),D,2);ln((79,96),(79+1762*t/times[-1],96),X,3)
 ln((120,894),(1800,894),D,2)
 lines=caps[i]
 for k,l in enumerate(lines):txt(960,967+(k-(len(lines)-1)/2)*53,l,40,W)
 c.get_target().flush()
def check(ids):
 im=Image.new('RGB',(3*450,254*ceil(len(ids)/3)))
 for k,no in enumerate(ids):
  j=int(no);frame(ler(times[j],times[j+1],no-j or .78))
  im.paste(Image.frombytes('RGB',(1920,1080),buf.tobytes(),'raw','BGRX').resize((450,254)),(450*(k%3),254*(k//3)))
 im.save(media/'check.jpg',quality=96)
def file(j):return media/f'scene{j:02}.mp4'
def render(j):
 a,b=parts[j-1][0],ends[j-1]
 first,last=round(times[a]*30),round(times[b]*30)
 with av.open(str(file(j)),'w') as mux:
  stream=mux.add_stream('h264_nvenc',rate=30)
  stream.width=1920;stream.height=1080;stream.pix_fmt='yuv420p'
  stream.options={'preset':'p4','rc':'vbr','cq':'16','b':'0','bf':'0'}
  stream.codec_context.max_b_frames=0
  reformat=av.video.reformatter.VideoReformatter()
  for n in range(first,last):
   frame((n+.5)/30)
   image=av.VideoFrame.from_numpy_buffer(buf,format='bgra')
   yuv=reformat.reformat(image,format='yuv420p')
   yuv.pts=n-first
   for pkt in stream.encode(yuv):mux.mux(pkt)
  for pkt in stream.encode():mux.mux(pkt)
 print(j,last-first,flush=True)
if __name__=='__main__':
 if sys.argv[1]=='check':check(list(map(float,sys.argv[2:])))
 elif sys.argv[1]=='render':
  for j in map(int,sys.argv[2:]):render(j)

