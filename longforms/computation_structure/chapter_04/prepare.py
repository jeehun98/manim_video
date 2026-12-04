"""Derive narration documents and scene contracts from approved timing.json."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
d=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
sentences=d['sentences'];scenes=d['scenes']
def stamp(s):return f'00:{s//60:02}:{s%60:02},000'
def wrap(s):
 lines=[];line=''
 for w in s.split():
  if line and len(line)+len(w)+1>53:lines.append(line);line=w
  else:line=(line+' '+w).strip()
 return '\n'.join(lines+[line])
(HERE/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(s["start"])} --> {stamp(s["end"])}\n{wrap(s["text"])}' for i,s in enumerate(sentences))+'\n',encoding='utf-8')
(HERE/'tts_script.txt').write_text('\n\n'.join(s['text'] for s in sentences)+'\n',encoding='utf-8')
(HERE/'master_script.md').write_text('# Chapter 4. 계산 구조의 분해 — 고속 푸리에 변환\n\n사용자 확정 22문장·145초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 계산 구조의 분해 — 고속 푸리에 변환\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 145\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
conditions='DFT는 음의 부호 규약'+' W_N=exp(-2πi/N)을 사용한다. 짝수/홀수는 0부터 시작하는 인덱스 기준. E와 O는 길이4 부분변환이며 k에 대해 주기4. W8^(k+4)=−W8^k. T=W8^k O는 두 출력에 공유된다. 이 영상의 radix-2 재귀는 N=2^m 조건. 64는 직접 표현의 가중 입력 항 수이며 실제 최적화된 명령어 수가 아니다. N²와 N log₂N 그래프는 성장률 지표이고 정확한 연산 명령 수 비교가 아니다. 신호 그래프의 오른쪽은 비정규화 DFT 절댓값. FFT 그래프는 비트 반전 입력 순서 0,4,2,6,1,5,3,7과 정순 출력이며 회전 계수·부호는 개략화한다. 하한 그래프는 특정 문제의 증명된 하한이 아닌 개념도.'
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 script='\n\n'.join(a['text'] for a in sentences if s['start']<=a['start'] and a['end']<=s['end'])
 (p/'script.txt').write_text(script+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {s["title"]}\n\n## 목적과 핵심 주장\n\n{s["visual"]}\n\n## 앞 장면에서 받은 내용\n\n{scenes[i-1]["title"] if i else "계산 결과의 재사용"}\n\n## TTS와 확정 길이\n\n{script}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 확정 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{s["visual"]} 세부 시간과 수식은 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n상단 CHAPTER 4와 장면 소제목, 하단 y=-3.65 전체 문장 자막. 다음 장면: {scenes[i+1]["title"] if i+1<len(scenes) else "계산의 하한에 대한 질문으로 종료. 다음 장 소스나 음원은 가정하지 않음."}\n\n## 정확성 조건\n\n{conditions}\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 4 — 계산 구조의 분해: FFT\n\n사용자 확정 22문장·145초. 16:9 1920×1080·30fps·20개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.\n\n실행: `python longforms/computation_structure/chapter_04/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_04/build.py --preview --scenes 02,05,09,10,12,16`\n\n결과: `exports/computation_structure_04_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. 수학 검증은 verify_math.py.\n',encoding='utf-8')
