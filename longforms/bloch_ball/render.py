from movie import *
import movie as m
def frame(t):
 clock.set_value(t);m.T=clock.get_value();j=m.i=bisect.bisect_right(tim,t)-1;m.u=(t-tim[j])/(tim[j+1]-tim[j]);base()
 if j<32:beginning()
 elif j<63:m.plane()
 elif j<94:m.space()
 else:m.matrix()
 c.get_target().flush()
a,b=map(int,sys.argv[1:3])
if len(sys.argv)>3:
 ids=list(map(int,sys.argv[3:]));im=Image.new('RGB',(480*3,270*ceil(len(ids)/3)))
 for k,j in enumerate(ids):
  frame(ler(tim[j],tim[j+1],.72));im.paste(Image.frombytes('RGB',(1920,1080),buf.tobytes(),'raw','BGRX').resize((480,270)),(480*(k%3),270*(k//3)))
 im.save('check.jpg',quality=94)
else:
 start,end=round(tim[a]*30),round(tim[b]*30)
 pr=subprocess.Popen(f'ffmpeg -loglevel error -y -f rawvideo -pix_fmt bgra -s 1920x1080 -r 30 -i - -c:v h264_nvenc -preset p4 -rc vbr -cq 16 -b:v 0 -pix_fmt yuv420p -bf 0 part{a}.mp4'.split(),stdin=-1)
 for n in range(start,end):
  frame((n+.5)/30);pr.stdin.write(buf.data)
 pr.stdin.close();assert pr.wait()==0
 print(a,end-start)
