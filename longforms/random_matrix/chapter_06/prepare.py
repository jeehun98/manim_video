"""Confirmed 80-second narration and three reproducible Wigner ensembles."""
import json,math
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
LINES=[
'정규분포 대신 균등분포와 마이너스 1, 1만을 동일한 확률로 선택하는 이산분포를 사용해 보겠습니다.',
'세 분포의 평균과 분산을 각각 0과 1로 맞춘 뒤, 무작위 대칭행렬을 만들어 보겠습니다.',
'행렬을 색상으로 표현하면 서로 다른 특징이 나타납니다. 특히 두 가지 값으로만 구성된 행렬에서는 두 가지 색상만 나타납니다.',
'하지만 각각의 행렬을 루트 n으로 나누어 정규화하고 크기를 증가시키면, 세 고유값 분포는 모두 동일한 반원에 가까워집니다.',
'앞에서 살펴본 경로들을 이용하면 이러한 결과를 이해할 수 있습니다.',
'정규분포에서 선택한 숫자의 네제곱에 대한 기댓값은 3이지만, 마이너스 1과 1 중에서 선택한 숫자의 경우에는 1입니다.',
'이처럼 난수의 고차 모멘트가 다르면 일부 경로의 기댓값도 달라집니다. 하지만 극한에서 지배적으로 남는 경로에서는 각각의 난수가 두 번씩 사용됩니다.',
'따라서 세 분포 모두에서 동일한 기댓값을 얻을 수 있습니다.',
'이처럼 서로 다른 확률적 모형에서 일정한 조건 아래 동일한 극한 성질이 나타나는 현상을 보편성이라고 합니다.',
'이는 여러 확률변수를 더할 때 개별 분포의 차이에도 불구하고 일정한 조건 아래 정규분포가 나타나는 중심극한정리와 유사한 관점입니다.',
'다만 여기서는 숫자들을 더하는 대신 행렬을 구성하고 그 고유값을 계산하는 과정에서 새로운 보편적 분포가 나타납니다.',
'그렇다면 난수의 분포는 그대로 유지하면서 난수 사이의 관계만 바꾸면 어떨까요?']
ENDS=[6,12,19,27,31,38,47,51,58,67,75,80]
NAMES=['세 입력 분포','평균과 분산 통일','다른 행렬의 색상 패턴','동일한 반원 극한','원소 곱과 경로','네제곱 기댓값의 차이','고차 모멘트의 영향과 소멸','두 번 반복의 공통 기댓값','보편성','중심극한정리의 비유','다른 결합·다른 극한','분포를 고정하고 관계를 질문']
PLANS=['정규밀도·표준화 균등밀도·±1 확률질량을 나란히. 밀도와 질량을 구분.', '모집단 평균0·분산1을 확인하고 독립 상삼각을 대칭 복사한 행렬로 이동.', '같은 색상 기준으로10×10 부분행렬 확대. ±1에서는 정확히 두 색. 표본을 재중심화하지 않음.', '실제 n100→500→1000 고유값 히스토그램을 고정 좌표축에서 변환. W=A/√n과 반원 이론밀도 표시.', '대칭행렬 내부를 독립 연결 X,Y의 네 단계 닫힌 경로로 연결.', '정규3·균등9/5·이산1의 네제곱 기댓값을 비교.', '한 연결4회 경로는 기여가0으로, 두 연결2회 경로는 구조당1로 수렴. 각 분포 고차 모멘트 차이는 전자에만 남음.', '세 분포의 E[X²Y²]=1을 동일한 두 연결 경로로 정렬.', '독립 상삼각·평균0·분산1·대칭성·√n 정규화를 조건으로 세 입력과 같은 반원 극한.', '정규화한 iid 합의 실제 시행 분포. 이산 합은 격자 질량·마커이며 유한 m에서 연속밀도인 것처럼 그리지 않음.', '같은 세 재료에서 정규화한 합→정규분포, 행렬의 스펙트럼→반원분포를 평행하게 비교.', '정규 입력 분포는 고정. a14=a41의 관계에 질문 표시. 실제 대칭성 제거 결과나 다음 장 번호는 제시하지 않음.']
KINDS=['normal','uniform','rademacher']
def main():
 rng=np.random.default_rng(42);d={'bins':np.linspace(-2.5,2.5,26)};checks=[]
 def sample(kind,shape):
  if kind=='normal':return rng.standard_normal(shape)
  if kind=='uniform':return rng.uniform(-np.sqrt(3),np.sqrt(3),size=shape)
  return rng.choice([-1.,1.],size=shape)
 for n in [100,500,1000]:
  for kind in KINDS:
   upper=np.triu(sample(kind,(n,n)));a=upper+np.triu(upper,1).T;w=a/np.sqrt(n);e=np.linalg.eigvalsh(w)
   assert np.allclose(a,a.T) and np.all(np.abs(e)<2.5)
   if kind=='rademacher':assert set(np.unique(a))=={-1,1}
   d[f'a_{kind}_{n}']=a[:10,:10];d[f'e_{kind}_{n}']=e
   density,_=np.histogram(e,bins=d['bins'],density=True);assert np.isclose(np.sum(density*np.diff(d['bins'])),1)
   checks.append(dict(kind=kind,n=n,mean_eigenvalue=float(e.mean()),m2=float(np.mean(e**2)),m4=float(np.mean(e**4)),histogram_area=float(np.sum(density*np.diff(d['bins'])))))
 for m in [1,5,30]:
  for kind in KINDS:d[f'clt_{kind}_{m}']=sample(kind,(20000,m)).sum(axis=1)/np.sqrt(m)
 np.savez_compressed(R/'experiments.npz',**d)
 report=dict(seed=42,matrix_sizes=[100,500,1000],matrix_samples_per_setting=1,clt_trials=20000,clt_summands=[1,5,30],population_mean=[0,0,0],population_variance=[1,1,1],fourth_moment=[3,9/5,1],sixth_moment=[15,27/7,1],matrix_checks=checks,population_standardization_not_sample_centering=True,source='https://terrytao.wordpress.com/2010/02/02/254a-notes-4-the-semi-circular-law/')
 (R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';sd.mkdir(parents=True,exist_ok=True)
  timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d}. {name}\n\n## 주장·확정 내레이션\n{text}\n\n{start}–{end}초, {end-start}초. 사용자 확정 발화시간. 음원 미제공·무음.\n\n## 화면과 연결\n{plan}\n\n## 조건과 정확성\n상삼각 및 대각을 독립 추출한 실수 대칭행렬. N(0,1), U(−√3,√3), 동일 확률 ±1의 모집단 평균0·분산1. 표본 평균·분산을 강제로 맞추지 않아 ±1의 두 값을 유지한다. 동일한 값에 동일한 색. W=A/√n. 유한 n 히스토그램을 이론 반원으로 교체하지 않음. 경로별 기여도는 구조 하나이며 전체 m4의 유한 n 식이 아니다. 고차 모멘트가 유한한 현재 세 모형의 모든 고정 차수 모멘트와 변동 제어가 극한 근거. 보편성은 여기서 전역 스펙트럼 법칙의 의미. CLT는 iid 평균0·분산1의 정규화한 합이며 유한 이산합을 연속밀도로 오해시키지 않음. 질문으로 끝내며 결과 예고 없음. 자막 독립 하단 영역.\n',encoding='utf-8');start=end
 for filename,obj in [('timing.json',dict(duration=80,source='user sentence end times',lines=timing)),('manifest.json',manifest)]:
  (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'master_script.md').write_text('# 6장. 난수의 종류를 바꾸어도 반원이 나타날까? — 보편성\n\n'+'\n\n'.join(f'## {t["start"]}–{t["end"]}초\n\n{t["text"]}' for t in timing),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(t.replace('루트 n','루트 엔').replace(' 0',' 영').replace(' 1',' 일') for t in LINES)+'\n',encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t["start"])} --> {stamp(t["end"])}\n{t["text"]}' for i,t in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch06\ntitle: "보편성"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 print(json.dumps(checks,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
