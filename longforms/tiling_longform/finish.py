from film import *
import subprocess as sub,json,zipfile,textwrap
def stamp(t):
 ms=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
captions=[]
for i,(_,s) in enumerate(rows):
 a,b=ends[i:i+2];units=textwrap.wrap(s,width=42,break_long_words=False)
 assert ' '.join(units)==s
 n=len(units)
 for j,u in enumerate(units):
  z=(b-a)/n
  captions.append(f'{len(captions)+1}\n{stamp(a+z*j)} --> {stamp(a+z*(j+1))}\n{u}\n')
Path('tiling.srt').write_text('\n'.join(captions),encoding='utf-8-sig')
Path('chapters.txt').write_text('\n'.join('%02d:%02d %s'%(v//60,v%60,name) for v,name in zip(cuts,names)),encoding='utf8')
Path('parts.txt').write_text(''.join(f"file 'part{i}.mp4'\n" for i in range(9)))
for i in range(9):
 with av.open('part%d.mp4'%i) as file:
  s=file.streams.video[0]
  assert s.frames==(cuts[i+1]-cuts[i])*30 and s.average_rate==30
sub.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','parts.txt','-c','copy','-movflags','+faststart','tiling.mp4'],check=True)
times=[5,41,51,57,80,93,113,128,152,173,201,211,217,234,244,281,290,305,326,352,366,396,423,479]
sheet=Image.new('RGB',(1600,225*6))
with av.open('tiling.mp4') as file:
 s=file.streams.video[0];s.thread_type='AUTO'
 assert (s.width,s.height)==(1920,1080)
 for i,frame in enumerate(file.decode(video=0)):
  assert abs(frame.time-i/30)<.0001
  if i%30==0 and i//30 in times:
   k=times.index(i//30)
   sheet.paste(frame.to_image().resize((400,225)),(k%4*400,k//4*225))
 assert i+1==ends[-1]*30
 sheet.save('preview.jpg',quality=94)
 result=dict(frames=i+1,seconds=ends[-1],resolution=[s.width,s.height],fps=float(s.average_rate),sentences=len(rows),subtitles=len(captions),chapters=cuts,full_decode=True,audio=len(file.streams.audio))
 print(result)
 Path('verification.json').write_text(json.dumps(result,indent=2))
with zipfile.ZipFile('source.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in ['film.py','finish.py','design.json','script.txt','chapters.txt','tiling.srt','verification.json','README.md']:z.write(p)
