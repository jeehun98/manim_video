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
(HERE/'master_script.md').write_text('# Chapter 8. 계산의 규칙을 바꾸면 무엇이 가능해지는가 — 양자 계산과 쇼어 알고리즘\n\n사용자 확정 29문장·188초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in sentences),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 계산의 규칙을 바꾸면 무엇이 가능해지는가 — 양자 계산과 쇼어 알고리즘\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 188\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in scenes),encoding='utf-8')
conditions='진폭과확률을구분하고정규화. QFT는양의위상관례로모든계산을통일. Q16은단순화된예시이며일반적인쇼어알고리즘의정밀도선택이아님. 모듈러거듭제곱은하나의공동상태를만들고개별고전결과표가아님. 함수레지스터의가능한측정결과1을조건부예시로사용하며성공사후선택이필수인것처럼표현하지않음. 주기는최소양의위수이며서로소·짝수위수·a^(r/2)≢-1조건을표시. 측정은모든함수값을읽는것아님. k0은정보없고다른결과도후보검증과재시도필요. 일반적으로연분수사용. L은N의비트수. 쇼어는확률적양자계산과고전후처리결합. BQP는균일다항시간판별문제,모든입력에서정답≥2/3. NP전체의BQP포함은미해결.'
for i,s in enumerate(scenes):
 p=HERE/'scenes'/s['id'];p.mkdir(parents=True,exist_ok=True)
 script='\n\n'.join(a['text'] for a in sentences if a['start']<s['end'] and a['end']>s['start'])
 (p/'script.txt').write_text(script+'\n',encoding='utf-8')
 (p/'spec.md').write_text(f'# Scene {s["id"]}. {s["title"]}\n\n## 목적과 핵심 주장\n\n{s["visual"]}\n\n## 앞 장면에서 받은 내용\n\n{scenes[i-1]["title"] if i else "동일한 문제의 서로 다른 알고리즘"}\n\n## TTS와 확정 길이\n\n{script}\n\n{s["start"]}–{s["end"]}초, {s["end"]-s["start"]}초. 사용자 확정 종료 시각. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\n\n{s["visual"]} 세부 시간과 수식은 scene.py의 s{s["id"]}.\n\n## 시작·종료 상태와 연결\n\n상단 CHAPTER 8와 장면 소제목, 하단 y=-3.65 전체 문장 자막. 다음 장면: {scenes[i+1]["title"] if i+1<len(scenes) else "ETH의 역사적 연구 동기 소개로 종료. 다음 장 소스나 음원은 가정하지 않음."}\n\n## 정확성 조건\n\n{conditions}\n',encoding='utf-8')
for shot in scenes:
 overlapping=[a for a in sentences if a['start']<shot['end'] and a['end']>shot['start'] and not (shot['start']<=a['start'] and a['end']<=shot['end'])]
 if overlapping:
  p=HERE/'scenes'/shot['id']/'spec.md'
  p.write_text(p.read_text(encoding='utf-8')+'\n문장 공유: script.txt는 시간 경계를 가로지르는 문장의 공통 원문을 포함한다. 전체 원고에서는 한 번 읽으며 씬별로 중복 합성하지 않는다. 단어 경계는 추정하지 않는다.\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 8 — 양자 계산과 쇼어 알고리즘\n\n사용자 확정 29문장·188초. 16:9 1920×1080·30fps·23개 독립 씬. 음원 미제공으로 무음·전체 내레이션 자막. 앞 장과 동일한 상단 챕터·소제목·하단 자막 배치.\n\n실행: `python longforms/computation_structure/chapter_08/build.py`\n\n대표 씬: `python longforms/computation_structure/chapter_08/build.py --preview --scenes 03,04,10,14,15,16,17,18,20`\n\n결과: `exports/computation_structure_08_long.mp4` 및 `.srt`. 부분 수정은 `--scene 12`로 독립 렌더. 공통 layout.py·한글 테마 함수·기존 해시 캐시와 검증/concat 도구 재사용. 위수·GCD·정규화·QFT·부분 측정·간섭 검증은 verify_math.py. 정의·수학 참고: [IBM Shor 알고리즘](https://quantum.cloud.ibm.com/learning/en/courses/fundamentals-of-quantum-algorithms/phase-estimation-and-factoring/shor-algorithm), [IBM 복잡도 분류](https://quantum.cloud.ibm.com/learning/en/courses/quantum-computing-in-practice/applications-of-qc). 확인일 2026-12-04. 예시는 상태벡터의 정확한 수치 시뮬레이션이며 실제 양자 하드웨어 실험이 아니다.\n',encoding='utf-8')
