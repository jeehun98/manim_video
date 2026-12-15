from scene import *
import subprocess
preview='--preview' in sys.argv
if preview:
 sheet=Image.new('RGB',(1080,1920))
 for j,sec in enumerate([3,10,17,27.5,38,59,72,78,96,101,114,117,127,132,141,160]):
  sheet.paste(frame(sec*30,270),(270*(j%4),480*(j//4)))
 sheet.save(root/'media/flip01_check.png')
 for f in range(0,4860,8):frame(f,180)
else:
 path=root/'exports/flip01.mp4'
 with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE) as proc:
  last=None
  for f in range(4860):
   if True:
    last=frame(f,1080).tobytes()
   proc.stdin.write(last)
   if f%1200==0:print(f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('FFmpeg render failed')





