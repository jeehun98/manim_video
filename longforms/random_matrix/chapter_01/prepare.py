"""Exact user narration and reproducible independent-entry experiment records."""
import itertools,json,shutil
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[2]
LINES=[
'공정한 동전을 던져 앞면이 나오면 1을, 뒷면이 나오면 마이너스 1을 부여해 보겠습니다.',
'이러한 시행을 네 번 독립적으로 반복하고, 그 결과를 2행 2열의 행렬에 배치하겠습니다.',
'각각의 원소가 두 가지 값을 가질 수 있으므로 만들어질 수 있는 행렬은 모두 16가지이며, 각각의 행렬은 동일한 확률로 등장합니다.',
'하나의 숫자가 확률적으로 결정되는 것에서 행렬 전체가 확률적으로 결정되는 것으로 관점을 확장한 것입니다.',
'물론 행렬의 원소를 두 가지 값으로 제한할 필요는 없습니다. 균등분포나 정규분포에서 숫자를 선택할 수도 있습니다.',
'그런데 행렬은 단순히 여러 숫자를 나열한 것이 아니라, 벡터에 작용하여 공간을 변형시키는 하나의 선형변환으로 해석할 수 있습니다.',
'따라서 행렬을 무작위로 생성한다는 것은 공간을 변형시키는 방식 자체를 무작위로 결정하는 것이라고 볼 수 있습니다.',
'매번 서로 다른 변환이 만들어진다면, 이러한 변환들의 성질을 어떻게 비교하고 연구할 수 있을까요?']
ENDS=[5,11,19,26,33,41,48,54]
NAMES=['동전의 결과를 숫자로','독립 시행으로 행렬 생성','가능한 16개 행렬','행렬 전체가 확률적 결과','원소의 생성 분포 확장','행렬의 열과 기본 벡터','무작위 선형변환','변환을 비교하는 질문']
PLANS=[
'0–1초 원소에서 동전으로, 1–3.5초 동전 회전과 두 면, 3.5–5초 두 결과와 각 확률 1/2.',
'5–6초 행렬 공간으로 이동, 6–10.8초 네 독립 시행에서 나온 숫자를 순서대로 복사, 10.8–11초 A0 완성.',
'11–16초 각 원소의 두 선택을 부분 행렬의 2→4→8→16개 분기로 표시, 16–19초 4×4 배열과 각 확률 1/16.',
'19–22초 두 숫자와 16개 행렬을 나란히 비교, 22–24초 행렬 전체 선택, 24–26초 선택한 A0로 카메라 확대.',
'26–28초 이산 확률질량, 28–30.5초 균등밀도와 추출, 30.5–33초 정규밀도와 추출. 이산 질량을 밀도로 연속 변형하지 않음.',
'33–35초 A0와 기준 격자로 이동, 35–39초 각 열을 Ae1·Ae2로 대응, 39–41초 격자와 단위 정사각형의 선형변환.',
'41–42초 첫 변환 관찰, 42–45초 초기 격자로 돌아간 뒤 반대 회전 행렬 적용, 45–47초 초기 격자에서 계수 1 행렬 적용, 47–48초 세 변환 비교.',
'48–50초 세 행렬과 변형 비교, 50–52초 벡터 강조, 52–54초 중앙 기준 평면과 여러 방향 벡터. 고유값 용어·다음 장 예고·엔드카드 없음.']
def main():
 rng=np.random.default_rng(20261206)
 ensemble=np.array(list(itertools.product([1.,-1.],repeat=4))).reshape(16,2,2)
 a=np.array([[1.,-1.],[1.,1.]])
 np.savez_compressed(R/'experiments.npz',ensemble=ensemble,a0=a,uniform=rng.uniform(-1,1,(2,2)),normal=rng.normal(size=(2,2)),transforms=np.array([a,[[1,1],[-1,1]],[[1,1],[1,1]]]))
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';shutil.copytree(ROOT/'longforms/_template/scenes/01_example',sd,dirs_exist_ok=True)
  timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d} {name}\n\n## 목적과 주장\n{name}.\n'+f'\n## 앞 장면과 연결\n동전·A0·가능한 행렬·기준 평면을 재사용하며 카메라 관찰 범위를 확장한다.\n\n## 확정 내레이션\n{text}\n\n사용자 확정 {start}–{end}초, {end-start}초. 음원 미제공.\n\n## 화면·애니메이션\n{plan}\n\n## 화면 텍스트\nvisuals.py 해당 shot 메서드의 수식·라벨. 원문 자막은 하단 별도 영역.\n\n## 시작·종료 상태\n이전 대상의 위치를 유지하며 다음 관찰 공간으로 카메라 이동. 마지막은 중앙 기준 평면과 방향 벡터.\n\n## 정확성\n네 공정한 독립 시행. 대칭성 조건 없음. 16개 행렬을 중복 없이 완전 열거, 각각 확률 1/16. 이산 확률질량과 연속 밀도 구분. 행렬의 열은 기본 벡터의 상. 변환은 항상 원래 격자에서 계산하며 이전 변환에 합성하지 않음. 비교 행렬은 가능한 결과에서 선정한 대표 사례.\n',encoding='utf-8')
  if i==8:(sd/'scene.py').write_text((R/'ending_scene.template').read_text(encoding='utf-8'),encoding='utf-8')
  start=end
 (R/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'timing.json').write_text(json.dumps(dict(duration=54,source='user sentence end times',lines=timing),ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(LINES)+'\n',encoding='utf-8')
 (R/'master_script.md').write_text('# 1장. 행렬을 확률적 대상으로 바라보기\n\n사용자 확정 8문장·54초.\n\n'+'\n\n'.join(f'## {x["start"]}–{x["end"]}초\n\n{x["text"]}' for x in timing),encoding='utf-8')
 def stamp(t):return f'00:00:{t:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(x["start"])} --> {stamp(x["end"])}\n{x["text"]}' for i,x in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch01\ntitle: "행렬을 확률적 대상으로 바라보기"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 assert len(np.unique(ensemble.reshape(16,4),axis=0))==16
 assert np.array_equal(a[:,0],[1,1]) and np.array_equal(a[:,1],[-1,1])
 assert np.linalg.matrix_rank(ensemble[0])==1
 (R/'numerical_verification.json').write_text(json.dumps(dict(unique_matrices=16,probability_each=1/16,probability_sum=1,independent_entries=True,determinants=[float(np.linalg.det(m)) for m in [a,[[1,1],[-1,1]],[[1,1],[1,1]]]]),indent=2),encoding='utf-8')
 print('Prepared eight independent shots / 54 seconds.',flush=True)
if __name__=='__main__':main()
