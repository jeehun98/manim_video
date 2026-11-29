"""Preserve user inputs and generate scene contracts from supplied timestamps."""
from pathlib import Path
import re,json,shutil
R=Path(__file__).resolve().parent
SCRIPT=Path('C:/Users/as042/.codex/attachments/92614bcb-afd8-4f58-9acc-71aa3b63c64a/붙여넣은 텍스트.txt')
BOARD=Path('C:/Users/as042/.codex/attachments/696fdcb3-bf02-4dd6-ae9c-31133ae30877/붙여넣은 텍스트.txt')
def main():
 text=SCRIPT.read_text(encoding='utf-8-sig');board=BOARD.read_text(encoding='utf-8-sig')
 (R/'master_script.md').write_text(text,encoding='utf-8');(R/'storyboard.md').write_text(board,encoding='utf-8')
 pairs=re.findall(r'([^\n]+)\s*\n\s*(\d+)\s*(?=\n|$)',text)
 lines=[];start=0
 for s,e in pairs:
  e=int(e);lines.append(dict(start=start,end=e,text=s.strip()));start=e
 assert start==591 and len(lines)>80
 (R/'timing.json').write_text(json.dumps(dict(duration=591,source='User sentence end times',lines=lines),ensure_ascii=False,indent=2),encoding='utf-8')
 matches=list(re.finditer(r'## \*\*Scene (\d+)\. (.*?)\*\*\s*\n\s*\*\*(\d+)–(\d+)초\*\*',board));assert len(matches)==41
 manifest=[]
 for j,m in enumerate(matches):
  n,title,a,b=int(m[1]),m[2],int(m[3]),int(m[4]);d=R/'scenes'/f'{n:02d}';d.mkdir(parents=True,exist_ok=True)
  relevant=[x for x in lines if a<=x['start']<b];spoken='\n\n'.join(x['text'] for x in relevant)
  (d/'script.txt').write_text(spoken+'\n',encoding='utf-8')
  excerpt=board[m.end():matches[j+1].start() if j+1<len(matches) else board.find('# **Manim',m.end())]
  (d/'spec.md').write_text(f'# Scene {n:02d} — {title}\n\n목적·핵심 주장: {title}\n\n확정 구간: {a}–{b}초 ({b-a}초). 사용자 문장 종료 시각 기준. 음원 미제공.\n\n앞 장면에서 받은 내용: '+('도입' if j==0 else manifest[-1]['title'])+'\n\n## TTS 원문\n\n'+spoken+'\n\n## 화면·애니메이션·화면 텍스트·정확성 조건\n\n'+excerpt+'\n\n시작·종료: 해당 콘티의 첫 상태와 마지막 상태. 다음 씬으로 컷 연결하며 전체 길이를 유지한다.\n',encoding='utf-8')
  (d/'scene.py').write_text('import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom animation import AnimatedScene\nclass Scene%02d(AnimatedScene):\n index=%d\n'%(n,n),encoding='utf-8')
  manifest.append(dict(id=f'{n:02d}',title=title,start=a,duration_seconds=b-a,directory=f'scenes/{n:02d}',class_name=f'Scene{n:02d}'))
 assert sum(x['duration_seconds'] for x in manifest)==591
 (R/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'scenes.yaml').write_text('id: precision_and_structure\ntitle: 더 정확한 수가 더 좋은 수일까?\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f"  - id: '{m['id']}'\n    directory: {m['directory']}\n    class: {m['class_name']}\n    duration_seconds: {m['duration_seconds']}\n" for m in manifest),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join((R/m['directory']/'script.txt').read_text(encoding='utf-8').strip() for m in manifest)+'\n',encoding='utf-8')
 def stamp(t):return f'{t//3600:02}:{t//60%60:02}:{t%60:02},000'
 (R/'captions.srt').write_text('\n\n'.join(f"{i}\n{stamp(l['start'])} --> {stamp(l['end'])}\n{l['text']}" for i,l in enumerate(lines,1))+'\n',encoding='utf-8')
 print(len(lines),'sentences;',len(manifest),'scenes; 591 seconds')
if __name__=='__main__':main()
