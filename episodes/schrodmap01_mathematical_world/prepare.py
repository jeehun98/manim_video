"""Authoritative user supplied sentences and end times; no timing estimation."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE='''지금 보이는 것은 슈뢰딩거 방정식과 연결되는 다양한 수학적 개념들입니다.|4
이 연결선을 하나씩 따라가며, 하나의 물리적 방정식이 어떻게 서로 다른 수학적 개념들과 연결되는지 살펴보겠습니다.|11
고전역학에서는 입자의 위치와 운동량을 통해 특정 순간의 상태를 하나의 점으로 표현할 수 있습니다.|18
하지만 이러한 표현만으로는 입자가 보여주는 간섭과 같은 양자역학적 현상을 충분히 설명할 수 없습니다.|24
따라서 양자역학에서는 입자의 상태를 파동함수라는 새로운 수학적 대상으로 표현합니다.|30
그리고 파동의 진폭과 위상을 함께 나타내기 위해 복소수를 사용합니다.|35
그렇다면 이렇게 표현된 입자의 상태는 시간에 따라 어떻게 변화할까요?|39
고전역학에서는 해밀턴 함수가 입자의 운동을 결정합니다.|43
이와 유사하게 양자역학에서는 해밀턴 작용소가 파동함수의 시간에 따른 변화를 결정합니다.|49
이러한 관계를 나타내는 것이 슈뢰딩거 방정식입니다.|52
흥미롭게도 상태를 표현하는 방법이 달라지면서, 물리량을 표현하는 방법 역시 달라집니다.|58
위치와 운동량 같은 물리량을 파동함수에 작용하는 연산으로 표현하는 것입니다.|63
그런데 이러한 연산들은 수행하는 순서에 따라 서로 다른 결과를 만들어 낼 수 있습니다.|68
이러한 성질은 불확정성 원리로 이어지며, 연산 순서에 따른 차이를 나타내는 교환자를 이용하면 하이젠베르크 방정식이라는 또 다른 형태의 운동 방정식을 얻을 수 있습니다.|78
한편, 행렬의 고유벡터와 고윳값을 구하는 것과 유사하게 해밀턴 작용소의 고유함수와 고윳값을 구할 수도 있습니다.|85
이를 통해 복잡한 파동함수를 여러 성분으로 분해하고, 각 성분의 시간에 따른 변화를 개별적으로 계산할 수 있습니다.|92
이러한 수학적 구조를 연구하는 분야가 스펙트럼 이론입니다.|95
그리고 흥미롭게도 이렇게 새롭게 구성된 양자역학에서 입자의 평균 위치와 평균 운동량의 변화를 계산하면, 처음 출발했던 고전역학의 운동 법칙과 밀접한 관계를 발견할 수 있습니다.|107
이러한 관계를 나타내는 것이 에렌페스트 정리입니다.|110
이제 조금 다른 방향으로 연결선을 따라가 보겠습니다.|113
지금까지는 주어진 퍼텐셜에 따라 파동이 어떻게 변화하는지를 계산했습니다.|118
그런데 이러한 질문의 방향을 반대로 바꿀 수도 있습니다.|121
파동이 어떻게 반사되고 투과되는지에 관한 충분한 정보를 통해, 파동이 지나온 퍼텐셜의 구조를 복원하는 것입니다.|128
이러한 문제를 다루는 분야가 역산란 이론입니다.|131
그리고 놀랍게도 이러한 수학적 방법은 양자역학과는 전혀 다른 물리적 현상을 설명하는 데에도 활용됩니다.|137
대표적으로 물결의 운동을 설명하는 KdV 방정식이 있습니다.|141
이 방정식은 비선형 방정식이기 때문에 일반적인 푸리에 분해만으로는 각각의 파동 성분의 시간에 따른 변화를 독립적으로 계산하기 어렵습니다.|150
하지만 물결의 형태를 슈뢰딩거형 작용소의 퍼텐셜로 표현하면, 새로운 수학적 구조를 발견할 수 있습니다.|157
물결의 형태를 산란 데이터라는 새로운 표현으로 변환하고, 그 데이터의 시간에 따른 변화를 계산한 뒤, 다시 원래의 물결로 복원하는 것입니다.|165
이를 역산란 변환이라고 하며, 적분가능계라는 또 다른 수학적 연구 분야로 이어집니다.|171
물리적 현상을 설명하기 위해 사용된 수학적 구조는, 물리적 현상들을 연결하고, 방정식을 해결하는 방법으로 발전하기도 합니다.|178'''
TITLES=['수학적 연결 지도','고전적 상태 표현의 한계','복소 파동함수','시간 발전과 해밀턴 작용소','작용소와 교환자','고유성분과 스펙트럼','에렌페스트 정리','산란과 역산란','물결과 KdV 방정식','역산란 변환','표현을 바꾸고, 구조를 발견하다']
BOUNDS=[0,11,24,35,52,78,95,110,131,157,171,178]
def stamp(t):
 return f'{t//3600:02}:{t//60%60:02}:{t%60:02},000'
def main():
 sentences=[];start=0
 for line in SOURCE.splitlines():
  text,end=line.rsplit('|',1);end=int(end)
  sentences.append(dict(start=start,end=end,text=text));start=end
 scenes=[dict(id=f'{i+1:02}',start=a,end=b,title=TITLES[i]) for i,(a,b) in enumerate(zip(BOUNDS,BOUNDS[1:]))]
 data=dict(duration=178,fps=30,timing_source='User supplied final narration and sentence end times',sentences=sentences,scenes=scenes)
 (HERE/'script.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (HERE/'timing.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 (HERE/'narration.md').write_text('# 슈뢰딩거 방정식에서 발견하는 수학적 세계\n\n사용자 제공 대본 · 178초 · 문장과 종료 시각 유지\n\n'+'\n\n'.join(f"{s['start']}–{s['end']}초\n\n{s['text']}" for s in sentences)+'\n',encoding='utf-8')
 (HERE/'tts_script.txt').write_text('\n\n'.join(s['text'].replace('KdV','케이 디 브이') for s in sentences)+'\n',encoding='utf-8')
 (HERE/'captions.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(s['start'])} --> {stamp(s['end'])}\n{s['text']}" for i,s in enumerate(sentences))+'\n',encoding='utf-8')
 for i in range(11):
  folder=HERE/'scenes'/f'{i+1:02}';folder.mkdir(parents=True,exist_ok=True)
  (folder/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[4]))\nfrom episodes.schrodmap01_mathematical_world.scene import MathWorld\nclass Shot{i+1:02}(MathWorld):\n    shot={i}\n",encoding='utf-8')
  (folder/'spec.md').write_text(f"# {TITLES[i]}\n\n{BOUNDS[i]}–{BOUNDS[i+1]}초. 좌상단 전체 지도 유지, 해당 노드와 연결 강조.\n사용자 확정 문장 및 종료 시각은 ../../script.json 참조. 음원 미제공: 무음.\n",encoding='utf-8')
if __name__=='__main__':main()
