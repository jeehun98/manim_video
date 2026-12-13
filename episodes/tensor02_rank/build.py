from scene import *
import hashlib
preview='--preview' in sys.argv
if preview:
 sheet=Image.new('RGB',(1080,1440))
 for j,sec in enumerate([4,21,30,42,49,57,61,90,98,116,139,153]):
  sheet.paste(frame(sec*30,270),(270*(j%4),480*(j//4)))
 sheet.save(root/'media/tensor02_check.png')
 for f in range(0,4740,8):frame(f,180)
else:
 path=root/'exports/tensor02.mp4'
 with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE) as proc:
  last=None
  for f in range(4740):
   if last is None or f in capstarts or f-starts[bisect.bisect_right(starts,f)-1]<60:
    last=frame(f,1080).tobytes()
   proc.stdin.write(last)
   if f%1200==0:print(f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('FFmpeg render failed')

