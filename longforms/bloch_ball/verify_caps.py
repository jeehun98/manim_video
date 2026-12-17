import av,re,hashlib
from pathlib import Path
from PIL import Image
def times(t):
 a,b,c,d=map(int,re.split('[:,]',t));return 3600*a+60*b+c+d/1000
cues=[(times(a)+times(b))/2 for a,b in re.findall(r'([\d:,]+) --> ([\d:,]+)',Path('display.srt').read_text(encoding='utf-8-sig'))]
def digest(name):
 h=hashlib.sha256()
 with av.open(name) as v:
  for pkt in v.demux(audio=0):h.update(bytes(pkt))
 return h.digest()
assert digest('bloch.mp4')==digest('captioned.mp4')
print('Audio identical')
sheet=Image.new('RGB',(960,4*270))
with av.open('captioned.mp4') as v:
 st=v.streams.video[0];print(st.frames,st.width,st.height,st.duration*st.time_base)
 assert st.frames==21273
 st.thread_type='AUTO';j=0
 for f in v.decode(st):
  if j>=len(cues):break
  if f.time<cues[j]:continue
  j+=1
  a=f.to_ndarray(format='yuv420p')[955:1075,:]
  assert (a>205).sum()>500,j
  assert a[:,:35].max()<160 and a[:,-35:].max()<160,j
  ids=[13,38,51,72,79,103,108,132]
  if j in ids:
   n=ids.index(j);sheet.paste(f.to_image().resize((480,270)),(480*(n%2),270*(n//2)))
assert j==132
print('132 caption checks passed')
sheet.save('test.png')
