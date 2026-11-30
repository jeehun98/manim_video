"""Typeset complete narration with display spelling, preserving supplied times."""
from pathlib import Path
import argparse,json,hashlib,subprocess
from PIL import ImageFont

R=Path(__file__).resolve().parent;W=R.parents[1]
REPLACEMENTS=[
 ('심플렉틱 오일러','Symplectic Euler'),('추드노프스키','Chudnovsky'),
 ('오일러','Euler'),('피보나치','Fibonacci'),('비트','bit'),
 ('루트 2','√2'),('루트 3','√3'),('열네자리','14자리'),
 ('열다섯자리','15자리'),('서른일곱자리','37자리'),('삼십팔퍼센트','38%'),
 ('첫 번째','1번째'),('두 번째','2번째'),('두 가지','2가지'),
 ('두 방법','2가지 방법'),('두 에너지','2가지 에너지'),
 ('두 종류','2종류'),('두 물질','2종류의 물질'),('두 단계','2단계'),
 ('두 개씩','2개씩'),('두 개','2개'),('한 개','1개'),('한 번','1번'),
 ('정사각형을 하나','정사각형을 1개'),('항을 하나','항을 1개'),
 ('이차방정식','2차방정식'),('이차 무리수','2차 무리수'),
 ('에이와 비라고','A와 B라고'),('에이는 에이와 비로, 비는 에이로','A는 A와 B로, B는 A로'),
]

def display(s):
 for a,b in REPLACEMENTS:s=s.replace(a,b)
 return s

def wrap(s,font,limit=1740):
 words=s.split();n=len(words);best=None
 # Balanced two-line wrapping at word boundaries; never shrink the font.
 if font.getlength(s)<=limit:return [s]
 for k in range(1,n):
  a=' '.join(words[:k]);b=' '.join(words[k:]);wa=font.getlength(a);wb=font.getlength(b)
  if max(wa,wb)<=limit:
   score=max(wa,wb)+abs(wa-wb)*.25
   if best is None or score<best[0]:best=(score,[a,b])
 assert best is not None,('Narration needs more than two lines',s)
 return best[1]

def stamp(t,ass=False):
 return f'{t//3600}:{t//60%60:02}:{t%60:02}.00' if ass else f'{t//3600:02}:{t//60%60:02}:{t%60:02},000'

def prepare():
 data=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines']
 font=ImageFont.truetype('C:/Windows/Fonts/malgun.ttf',38)
 lines=[dict(x,text=display(x['text']),wrapped=wrap(display(x['text']),font)) for x in data]
 assert len(lines)==87 and lines[0]['start']==0 and lines[-1]['end']==591
 assert all(a['end']==b['start'] for a,b in zip(lines,lines[1:]))
 for x in lines:
  assert all(font.getlength(s)<=1740 for s in x['wrapped'])
 (R/'display_captions.json').write_text(json.dumps(lines,ensure_ascii=False,indent=2),encoding='utf-8')
 srt='\n\n'.join(f"{i}\n{stamp(x['start'])} --> {stamp(x['end'])}\n"+'\n'.join(x['wrapped']) for i,x in enumerate(lines,1))+'\n'
 (R/'captions.srt').write_text(srt,encoding='utf-8')
 header='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Narration,Malgun Gothic,38,&H00E8E5E3,&H00E8E5E3,&H001D140F,&H001D140F,0,0,0,0,100,100,0,0,1,0.7,0,2,90,90,22,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
 events=[]
 for x in lines:
  text=r'\N'.join(x['wrapped']);events.append(f"Dialogue: 0,{stamp(x['start'],True)},{stamp(x['end'],True)},Narration,,0,0,0,,{text}")
 (R/'captions.ass').write_text(header+'\n'.join(events)+'\n',encoding='utf-8-sig')
 return lines

FILTER="scale=1696:954:flags=lanczos,pad=1920:1080:112:0:color=0x0F141D,ass=longforms/precision_and_structure/captions.ass"

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--prepare-only',action='store_true');args=parser.parse_args();lines=prepare()
 if args.prepare_only:
  print('87 complete captions; maximum 2 lines; 38 px; original sentence boundaries');return
 src=W/'exports/precision_and_structure_591s_animated_final.mp4';out=W/'exports/precision_and_structure_591s_animated_captioned.mp4'
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(src),'-map','0:v:0','-map_metadata','0','-map_chapters','0','-vf',FILTER,'-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(out)],cwd=W,check=True)
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_chapters','-show_format','-of','json',str(out)]))
 v=next(x for x in info['streams'] if x['codec_type']=='video')
 assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_read_frames']))==(1920,1080,'30/1',17730)
 assert abs(float(v['duration'])-591)<.001 and len(info['chapters'])==10
 assert not any(x['codec_type']=='audio' for x in info['streams'])
 out.with_suffix('.srt').write_bytes((R/'captions.srt').read_bytes())
 (R/'caption_verification.json').write_text(json.dumps(dict(output=str(out),duration=591,frames=17730,resolution=[1920,1080],fps=30,chapters=10,captions=len(lines),max_lines=max(len(x['wrapped']) for x in lines),font_size=38,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),captions_sha256=hashlib.sha256((R/'captions.ass').read_bytes()).hexdigest(),silent=True,filter=FILTER),ensure_ascii=False,indent=2),encoding='utf-8')
 print('COMPLETE',out,flush=True)

if __name__=='__main__':main()
