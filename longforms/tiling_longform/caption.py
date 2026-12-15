from pathlib import Path
import subprocess as sp, math,sys,json,zipfile
from PIL import Image,ImageFont
import av,numpy as np
from functools import lru_cache
font=ImageFont.truetype('malgunbd.ttf',48)
def split(s):
 words=s.split()
 @lru_cache(None)
 def best(i):
  if i==len(words):return 0,[]
  opts=[]
  for j in range(i+1,len(words)+1):
   u=' '.join(words[i:j]);w=font.getlength(u)
   if w>1630:break
   score,tail=best(j)
   opts.append((score+1+((1520-w)/600)**2-(.55 if u.endswith((',','면','고','는지','지만','에서','위해서는')) else 0),[u]+tail))
  return min(opts)
 return best(0)[1]
def stamp(cs):
 return '%d:%02d:%02d.%02d'%(cs//360000,cs//6000%60,cs//100%60,cs%100)
def srt(cs):return '0'+stamp(cs).replace('.',',')+'0'
ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Malgun Gothic,57,&H00FFFFFF,&H00FFFFFF,&H00191109,&H00191109,-1,0,0,0,100,100,0,0,1,1,0,5,0,0,0,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
a=0;caps=[];src=Path('script.txt').read_text(encoding='utf-8-sig').splitlines()
for row in src:
 end,s=row.split(' ',1);end=int(end)*100
 lines=([s[:s.index(' 일반적으로')],s[s.index(' 일반적으로')+1:]] if not a else split(s));assert ' '.join(lines)==s
 start=a;weights=[len(x.replace(' ','')) for x in lines]
 for i,u in enumerate(lines):
  b=start+round((end-start)*sum(weights[:i+1])/sum(weights))
  caps.append((a,b,u))
  ass+=f'Dialogue: 0,{stamp(a)},{stamp(b)},Default,,0,0,0,,{{\\pos(960,987)}}{u}\n'
  a=b
Path('ko.ass').write_text(ass,encoding='utf-8-sig')
Path('tiling_ko.srt').write_text('\n'.join(f'{i+1}\n{srt(a)} --> {srt(b)}\n{u}\n' for i,(a,b,u) in enumerate(caps)),encoding='utf-8-sig')
vf='crop=1920:1012:0:0,scale=1744:920:flags=lanczos,setsar=1,pad=1920:1080:88:0:color=0x091119,ass=ko.ass'
cmd=['ffmpeg','-y','-v','error','-i','tiling.mp4','-vf',vf]
if 'test' in sys.argv:
 print(len(caps),min(b-a for a,b,u in caps),caps[:4])
 sp.run(cmd+['-frames:v','1','sample.png'],check=True);quit()
out='tiling_ko.mp4'
sp.run(cmd+['-c:v','libx264','-crf','15','-preset','veryfast','-movflags','+faststart',out],check=True)
samples={round((a+b)*.15) for a,b,u in caps}
with av.open(out) as video:
 stream=video.streams.video[0];stream.thread_type='AUTO'
 assert (stream.width,stream.height,stream.average_rate)==(1920,1080,30)
 bounds=[]
 for i,p in enumerate(video.decode(video=0)):
  assert abs(p.time-i/30)<.0001
  if i in samples:
   img=p.to_ndarray(format='gray')[920:]
   y,x=np.where(img>190)
   assert x.min()>55 and x.max()<1865 and y.min()>5 and y.max()<133
   bounds.append([int(x.min()),int(x.max()),int(y.min()+920),int(y.max()+920)])
  if i==422*30:p.to_image().save('preview_ko.png')
 assert i+1==end*.3 and len(bounds)==len(caps)
 report=dict(seconds=end/100,frames=i+1,sentences=len(src),captions=len(caps),sampled_caption_bounds=bounds)
 Path('verification_ko.json').write_text(json.dumps(report))
 print(i+1,len(bounds))
with zipfile.ZipFile('source_ko.zip','w',zipfile.ZIP_DEFLATED) as z:
 for name in ['film.py','finish.py','caption.py','design.json','script.txt','chapters.txt','ko.ass','tiling_ko.srt','verification_ko.json','README.md']:z.write(name)

