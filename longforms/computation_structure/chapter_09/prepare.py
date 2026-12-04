"""Generate production documents without changing the approved narration."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
D=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
def stamp(s):return f'00:{s//60:02}:{s%60:02},000'
def wrap(s):
    rows=[];line=''
    for word in s.split():
        if line and len(line)+len(word)+1>53:rows.append(line);line=word
        else:line=(line+' '+word).strip()
    return '\n'.join(rows+[line])
(HERE/'tts_script.txt').write_text('\n\n'.join(s['text'] for s in D['sentences'])+'\n',encoding='utf-8')
(HERE/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(s["start"])} --> {stamp(s["end"])}\n{wrap(s["text"])}' for i,s in enumerate(D['sentences']))+'\n',encoding='utf-8')
(HERE/'master_script.md').write_text('# Chapter 9. 결국 우리는 무엇을 계산해야 하는가?\n\n확정 10문장·73초. 음원 미제공.\n\n'+'\n\n'.join(f'{s["start"]}–{s["end"]}초\n\n{s["text"]}' for s in D['sentences']),encoding='utf-8')
(HERE/'scenes.yaml').write_text('title: 결국 우리는 무엇을 계산해야 하는가?\nresolution: [1920, 1080]\nfps: 30\nduration_seconds: 73\nscenes:\n'+''.join(f'  - id: "{s["id"]}"\n    source: scene.py\n    class: {s["class"]}\n    duration_seconds: {s["end"]-s["start"]}\n    spec: scenes/{s["id"]}/spec.md\n' for s in D['scenes']),encoding='utf-8')
for scene,sentence in zip(D['scenes'],D['sentences']):
    p=HERE/'scenes'/scene['id'];p.mkdir(parents=True,exist_ok=True)
    (p/'script.txt').write_text(sentence['text']+'\n',encoding='utf-8')
    (p/'spec.md').write_text(f'# Scene {scene["id"]}. {scene["title"]}\n\n## 주장과 화면\n\n{scene["visual"]}\n\n## 확정 대본과 길이\n\n{sentence["text"]}\n\n{scene["start"]}–{scene["end"]}초, {scene["end"]-scene["start"]}초. 사용자 제공 종료 시각 준수. 음원 미제공.\n\n## 정확성·배치\n\n상단 시리즈 헤더와 소제목·하단 y=-3.65 전체 자막을 유지. 실제 곡선이나 특정 증명을 새로 제시하지 않는 개념도. 모든 하한은 정해진 계산 모형에 대한 주장. 50개의 쌍은 1부터100을 중복 없이 분할하며 합이101. 일부쌍 표시는 명시. 단순화된 1회 곱셈은 쌍의 수와 공통 합을 정리한 뒤의 표현. 이전에 검증한 회로·위상·레이아웃·렌더 도구를 재사용한다.\n',encoding='utf-8')
(HERE/'README.md').write_text('# Chapter 9 — 결국 우리는 무엇을 계산해야 하는가?\n\n확정 10문장·73초·10개 독립 씬. 16:9 1920×1080·30fps·전체 자막 포함 무음. 마지막 질문에서 종료하며 별도 엔드카드 없음.\n\n실행: `python longforms/computation_structure/chapter_09/build.py`\n\n대표 미리보기: `python longforms/computation_structure/chapter_09/build.py --preview --scenes 02,06,09,10`\n\n결과: `exports/computation_structure_09_long.mp4` 및 `.srt`. Chapter0의 자연수 배열 배치·같은 ChapterCamera·한글 테마·기존 해시 캐시와 길이/프레임 검증 도구를 재사용. 상한·하한 그림은 서로 다른 문제와 계산 모형에 대한 연구 방향의 개념도이며 특정 논문의 실제 복잡도 곡선이 아니다. 앞 장에서 확인한 연구 결과를 일반적 관점에서 연결하며 새로운 시사적 결과를 주장하지 않는다.\n',encoding='utf-8')
