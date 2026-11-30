"""Materialize the user-approved narration, scene specifications and subtitles."""
import json, textwrap
from caption_text import CAPTIONS
from pathlib import Path
R=Path(__file__).resolve().parent
SCRIPT='''6|우리가 익숙하게 사용하는 원주율과 자연상수는 수학에서 초월수라고 불리는 특별한 종류의 수에 속합니다.
15|이러한 수들은 단순히 소수점 이하의 숫자가 무한히 이어지는 것을 넘어, 어떠한 유한 차수의 유리수 계수 다항식의 근으로도 표현할 수 없다는 성질을 갖습니다.
21|그런데 이러한 성질을 갖는 수들은 예외적으로 존재하는 것이 아니라, 실수의 거의 전부를 차지합니다.
32|이번 영상에서는 먼저 다항식으로 표현할 수 있는 수의 범위를 살펴보고, 서로 다른 크기의 무한이 존재한다는 사실을 통해 왜 대부분의 실수가 초월수인지 알아보겠습니다.
39|이후에는 유리수를 이용한 근사의 정확도와 수의 대수적 구조 사이의 관계를 살펴보고, 이를 이용하여 초월수를 직접 만들어 보겠습니다.
45|그리고 지수함수의 성질을 이용하여 우리가 익숙하게 사용하는 원주율이 왜 초월수인지 알아보겠습니다.
51|마지막으로는 하나의 초월수가 어떻게 무한 차원의 새로운 연산 공간을 만들어 내는지 살펴보겠습니다.
63|이러한 과정을 통해 초월수가 갖는 수학적 성질뿐만 아니라, 우리가 수를 나타내기 위해 사용하는 수학적 표현에는 어떠한 한계가 존재하며, 그 한계를 통해 어떠한 새로운 구조를 발견할 수 있는지 알아보겠습니다.
68|먼저 우리가 알고 있는 수들을 다항식이라는 관점에서 살펴보겠습니다.
76|예를 들어, 삼분의 이라는 수는 두 정수의 비율로 표현할 수도 있지만, 삼 엑스 빼기 이가 영이 되는 일차 방정식의 해로 표현할 수도 있습니다.
82|루트 이와 같은 무리수 역시 엑스 제곱 빼기 이가 영이 되는 이차 방정식의 해로 표현할 수 있습니다.
93|황금비는 엑스 제곱 빼기 엑스 빼기 일이 영이 되는 이차 방정식의 해로 표현할 수 있으며, 서로 다른 두 무리수의 합인 루트 이 더하기 루트 삼 역시 하나의 사차 방정식의 해로 표현할 수 있습니다.
99|더 나아가 사칙연산과 근호만으로는 표현할 수 없는 수도 다항식의 해로 존재합니다.
106|이처럼 다항식을 이용하면 기존의 연산만으로는 표현하기 어려웠던 수를, 그 수가 만족하는 관계를 통해 나타낼 수 있습니다.
110|그렇다면 이러한 다항식은 어떠한 요소들로 구성되어 있을까요?
117|다항식은 변수의 거듭제곱에 각각의 계수를 곱하고, 이러한 항들을 유한하게 더한 형태로 구성됩니다.
124|여기서 계수의 범위를 유리수로 제한하고, 이러한 다항식의 근으로 나타낼 수 있는 수를 대수적 수라고 합니다.
134|우리는 다항식의 차수를 증가시키거나 각각의 계수를 변경함으로써 새로운 다항식을 구성할 수 있고, 이러한 다항식의 근을 통해 새로운 수들을 발견할 수 있습니다.
142|그런데 아무리 높은 차수의 다항식을 구성하고, 각각의 계수를 다양하게 변경하더라도 근으로 얻을 수 없는 수가 존재합니다.
144|대표적으로 루트 이와 원주율을 비교해 보겠습니다.
150|두 수 모두 소수점 이하의 숫자가 무한히 이어지며 일정한 주기로 반복되지 않는 무리수입니다.
156|하지만 루트 이의 거듭제곱 사이에는 제곱하면 이가 된다는 간단한 대수적 관계가 존재합니다.
167|반면 원주율은 어떠한 유한한 거듭제곱들을 선택하고 유리수 계수를 곱하여 결합하더라도, 모든 계수가 영인 경우를 제외하면 그 결과를 영으로 만들 수 없습니다.
172|이처럼 어떠한 영이 아닌 유리수 계수 다항식의 근으로도 나타낼 수 없는 수를 초월수라고 합니다.
183|따라서 대수적 수와 초월수의 차이는 소수점 이하의 숫자가 얼마나 복잡하게 나타나는지가 아니라, 그 수의 거듭제곱 사이에 어떠한 대수적 관계가 존재하는지에 있습니다.
192|그렇다면 다항식의 차수와 계수의 범위를 제한 없이 확장하여 가능한 모든 다항식을 구성한다면, 얼마나 많은 수를 표현할 수 있을까요?
196|그리고 그 범위는 실수 전체의 범위와 얼마나 큰 차이를 갖게 될까요?'''
SCENES=[(0,15,'초월수의 등장'),(15,21,'실수의 거의 전부'),(21,32,'서로 다른 크기의 무한'),(32,39,'근사의 정확도'),(39,45,'지수함수와 원주율'),(45,51,'하나의 수와 무한 차원'),(51,63,'수학적 표현의 범위'),(63,76,'유리수에서 다항식으로'),(76,93,'무리수의 다항식 표현'),(93,106,'근호를 넘어서는 표현'),(106,124,'다항식의 구성 요소'),(124,142,'차수와 계수의 확장'),(142,167,'같은 무리수, 다른 관계'),(167,183,'대수적 수와 초월수'),(183,196,'얼마나 많은 수를 표현할까?')]
lines=[];start=0
for row in SCRIPT.splitlines():
 end,txt=row.split('|',1);end=int(end);lines.append(dict(start=start,end=end,text=CAPTIONS.get(start,txt),spoken_text=txt));start=end
scenes=[dict(id=i,start=a,end=b,title=t) for i,(a,b,t) in enumerate(SCENES,1)]
(R/'timing.json').write_text(json.dumps(dict(duration=196,scenes=scenes,lines=lines),ensure_ascii=False,indent=2),encoding='utf-8')
(R/'narration.md').write_text('# 초월수 — 도입과 1장\n\n사용자 확정 27문장, 196초. 0–63초 도입, 63–196초 본문.\n\n'+'\n\n'.join(f"{r['start']}–{r['end']}초 · {r['text']}" for r in lines),encoding='utf-8')
(R/'tts_script.txt').write_text('\n\n'.join(r['spoken_text'] for r in lines)+'\n',encoding='utf-8')
def stamp(t):return f'{t//3600:02d}:{t//60%60:02d}:{t%60:02d},000'
(R/'captions.srt').write_text('\n\n'.join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n"+'\n'.join(textwrap.wrap(r['text'],width=56,break_long_words=False,break_on_hyphens=False)) for i,r in enumerate(lines,1))+'\n',encoding='utf-8')
for s in scenes:
 d=R/'scenes'/f"{s['id']:02d}";d.mkdir(parents=True,exist_ok=True)
 txt='\n'.join(r['spoken_text'] for r in lines if s['start']<=r['start']<s['end'])
 (d/'script.txt').write_text(txt+'\n',encoding='utf-8')
 (d/'scene.py').write_text(f'import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Film\nclass Transcendental{s["id"]:02d}(Film):\n    index={s["id"]}\n',encoding='utf-8')
 (d/'spec.md').write_text(f"# {s['id']:02d} · {s['title']}\n\n## 목적과 핵심 주장\n{s['title']}를 하나의 시각적 주장으로 전달한다.\n\n## 앞 장면과 연결\n계수·거듭제곱 슬롯과 동일 색상의 수를 재사용한다. 첫 장면은 원과 지수함수에서 시작한다.\n\n## TTS와 확정 길이\n{txt}\n\n사용자 제공 {s['start']}–{s['end']}초, {s['end']-s['start']}초. 음원 미제공.\n\n## 화면·시간대별 애니메이션·화면 텍스트\nvisuals.py의 shots({s['id']})가 절대 초 단위 이벤트와 화면 문구를 정의한다. 첫 화면 등장 → 수식 변환·강조 → 관계 해석. 매 이벤트 0.8초 변환 후 다음 확정 시각까지 유지한다. 16:9 좌우 비교, 본문 y=-2.45 이상, 자막 y=-3.45.\n\n## 시작·종료 상태와 다음 연결\n같은 수·다항식·계수 슬롯을 유지하여 의미를 바꾼다. 마지막 씬은 두 집합의 크기에 대한 질문에서 종료한다. 후속 장면은 아직 제작하지 않았다.\n\n## 정확성 조건\n다항식은 유한 차수, 유리수 계수, 영다항식 제외. 특정 근은 양수 또는 유일 실근으로 지정한다. 유한한 탐색은 초월성의 증명이 아니다. 대수적 실수도 조밀하며 유한 점 도식은 밀도나 측도를 나타내지 않는다. ‘거의 모든’은 르베그 측도 의미. 근호 생성은 유리수에서 출발한다. Q(π) 전체가 거듭제곱의 유한 선형결합이라는 주장은 하지 않는다.\n",encoding='utf-8')
(R/'scenes.yaml').write_text('id: transcendental_numbers_chapter_01\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f"  - id: '{s['id']:02d}'\n    directory: scenes/{s['id']:02d}\n    class: Transcendental{s['id']:02d}\n    duration_seconds: {s['end']-s['start']}\n" for s in scenes),encoding='utf-8')
