from scene import *
import subprocess,shutil
if '--preview' in sys.argv:
 sheet=Image.new('RGB',(1080,1920))
 for i,t in enumerate([4.7,16,28,39,46,55,68,79,92,97,105,127,139,150,157,168]):
  sheet.paste(frame(round(t*30),270),(270*(i%4),480*(i//4)))
 sheet.save(cache/'check.png')
else:
 out=cache/'final.mp4'
 out.parent.mkdir(exist_ok=True)
 with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE) as proc:
  for f in range(5100):
   proc.stdin.write(frame(f).tobytes())
   if f%1200==0:print(f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('encoding failed')
 out.replace(root/'exports/quantum14.mp4')
 shutil.copyfile(D/'captions.srt',root/'exports/quantum14.srt')

