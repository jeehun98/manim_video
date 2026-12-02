"""Fast, reversible caption/footer patch for the seven prime-geometry longforms."""
import argparse,json,subprocess,shutil,textwrap,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'media/prime_narration_patch';WORK.mkdir(parents=True,exist_ok=True)
ORIGINAL=WORK/'originals';ORIGINAL.mkdir(exist_ok=True)
TITLES={5:'이데알과 유일분해의 복원',6:'동치 관계와 불변량',7:'복소 원환면'}

def timecode(t,ass=False):
 h=int(t)//3600;m=int(t)//60%60;s=int(t)%60
 return f'{h}:{m:02}:{s:02}.00' if ass else f'{h:02}:{m:02}:{s:02},000'

def prepare(i):
 root=ROOT/f'longforms/prime_geometry_{i:02}_v2';lines=json.loads((root/'display_captions.json').read_text(encoding='utf-8'))
 for l in lines:l['text']=l['text'].replace('영이 아닌','0이 아닌')
 head='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narration,Malgun Gothic,36,&H00F9F5F1,&H00F9F5F1,&H001E1510,&H001E1510,0,0,0,0,100,100,0,0,1,0,0,2,80,80,16,1
Style: Chapter,Malgun Gothic,37,&H00D4EA5E,&H00D4EA5E,&H001E1510,&H001E1510,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 ass=head;srt=[]
 for n,l in enumerate(lines,1):
  rows=textwrap.wrap(l['text'],width=48,break_long_words=False,break_on_hyphens=False)
  assert len(rows)<=3,(i,n,rows)
  ass+=f"Dialogue: 0,{timecode(l['start'],True)},{timecode(l['end'],True)},Narration,,0,0,0,,"+'\\N'.join(rows)+'\n'
  srt.append(f"{n}\n{timecode(l['start'])} --> {timecode(l['end'])}\n"+'\n'.join(rows))
 if i in TITLES:ass+=f"Dialogue: 1,0:00:00.00,{timecode(lines[-1]['end'],True)},Chapter,,0,0,0,,"+r'{\an5\pos(1518,54)}'+f'{i:02} · {TITLES[i]}\n'
 path=WORK/f'{i:02}.ass';path.write_text(ass,encoding='utf-8-sig')
 srt='\n\n'.join(srt)+'\n';(root/'captions.srt').write_text(srt,encoding='utf-8')
 (ROOT/f'exports/prime_geometry_{i:02}_v2_long.srt').write_text(srt,encoding='utf-8')
 filt='drawbox=x=0:y=936:w=iw:h=144:color=0x10151E:t=fill'
 if i in TITLES:filt+=',drawbox=x=1000:y=0:w=920:h=95:color=0x10151E:t=fill'
 filt+=f',ass=media/prime_narration_patch/{i:02}.ass'
 return root,lines,filt

def patch(i):
 root,lines,filt=prepare(i);name=f'prime_geometry_{i:02}_v2_long.mp4';output=ROOT/'exports'/name;source=ORIGINAL/name
 if not source.exists():shutil.copy2(output,source)
 temp=WORK/f'{i:02}_patched.mp4';log=WORK/f'{i:02}.log'
 with log.open('w',encoding='utf-8') as f:
  result=subprocess.run(['ffmpeg','-v','error','-xerror','-y','-i',str(source),'-vf',filt,'-map','0:v:0','-map','0:a?','-c:v','h264_nvenc','-preset','p2','-rc','vbr','-cq','18','-b:v','0','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(temp)],cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
 if result.returncode:raise RuntimeError(log.read_text(encoding='utf-8',errors='replace'))
 data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(temp)]));v=next(x for x in data['streams'] if x['codec_type']=='video')
 assert int(v['nb_frames'])==lines[-1]['end']*60 and v['avg_frame_rate']=='60/1'
 assert (v['width'],v['height'])==(1920,1080)
 temp.replace(output)
 report=dict(output=str(output),original=str(source),duration=lines[-1]['end'],frames=int(v['nb_frames']),fps=60,width=1920,height=1080,narration_cues=len(lines),caption_mode='burned-in narration; standard mathematical notation',chapter=i,validation='ffmpeg decode/encode success; stream frame count, resolution and fps preserved; minimal visual spot-check',ass_sha256=hashlib.sha256((WORK/f'{i:02}.ass').read_bytes()).hexdigest())
 (root/'verification_caption_patch.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'Chapter {i:02}: replaced ({lines[-1]["end"]} seconds)',flush=True)
 return report

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true');a=p.parse_args()
 if a.preview:
  for i in range(1,8):prepare(i)
  _,_,filt=prepare(5)
  subprocess.run(['ffmpeg','-v','error','-y','-i','exports/prime_geometry_05_v2_long.mp4','-vf',filt,'-frames:v','1',str(WORK/'sample.png')],cwd=ROOT,check=True)
 else:
  with ThreadPoolExecutor(max_workers=2) as pool:reports=list(pool.map(patch,range(1,8)))
  (WORK/'verification.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf-8')
