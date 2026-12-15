from scene import *
import subprocess
preview='--preview' in sys.argv
if preview:
 sheet=Image.new('RGB',(1080,1920))
 for j,sec in enumerate([4,11,26,34,41,54,60,66,74,86,96,110,136,144,164,173]):
  sheet.paste(frame(sec*30,270),(270*(j%4),480*(j//4)))
 sheet.save(root/'media/inverse01_check.png')
 for f in range(0,5250,8):frame(f,180)
else:
 path=root/'exports/inverse01.mp4'
 with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE) as proc:
  last=None
  for f in range(5250):
   if True:
    last=frame(f,1080).tobytes()
   proc.stdin.write(last)
   if f%1200==0:print(f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('FFmpeg render failed')






