"""Reproducible numerical experiments and production records. Run before rendering."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json, shutil
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
R=Path(__file__).resolve().parent
ROOT=R.parents[2]
LINES=[
'지금 보이는 것은 각각의 원소를 무작위로 선택하여 만든 하나의 행렬입니다.',
'그런데 이 행렬에 대칭성을 부여하고 적절히 정규화한 뒤 고유값들을 살펴보면, 행렬의 크기가 증가할수록 일정한 반원 모양의 분포가 나타납니다.',
'매번 서로 다른 숫자로 행렬을 만들어도 전체적으로는 동일한 형태가 나타나는 것입니다.',
'이번 영상에서는 이러한 분포가 어떠한 원리로 만들어지는지 알아보기 위해, 행렬의 연산 과정에서 난수들이 서로 곱해지고 상쇄되는 방식을 살펴보겠습니다.',
'그리고 난수의 종류와 난수 사이의 관계를 각각 변경하면서, 어떤 수학적 성질은 유지되고 어떤 성질은 변화하는지 알아보겠습니다.',
'나아가 순수한 무작위 행렬에 규칙적인 정보를 추가하고, 그 정보의 존재를 고유값을 통해 발견할 수 있는지도 실험해 보겠습니다.',
'이러한 연구가 실제 데이터 분석과 양자역학, 그리고 리만 제타함수의 영점에 대한 연구로 어떻게 이어지는지 살펴보겠습니다.']
ENDS=[4,14,19,28,36,44,51]
NAMES=['숫자 하나에서 행렬로','대칭성과 반원 분포','다른 난수, 같은 극한','원소의 곱에서 닫힌 경로로','분포와 상관관계 변경','무작위성 속 신호','데이터·에너지·영점']
PLANS=[
'0–1초 숫자 변경, 1–3초 카메라 축소와 행렬 채움, 3–4초 행렬 관찰.',
'4–6초 상삼각 복사, 6–7.5초 정규화, 7.5–9초 고유값 추출, 9–13초 n=10/100/1000 실제 히스토그램, 13–14초 이론 곡선.',
'14–18초 동일 n=1000의 세 표본 행렬과 히스토그램 변경, 18–19초 고정 반원 강조.',
'19–21초 행렬 내부로 이동, 21–24초 원소를 닫힌 경로로 이동, 24–28초 독립 곱과 제곱의 반복 표본 평균 비교.',
'28–32초 정규/균등/이산 분포의 실제 고유값 비교, 32–36초 대칭 표본에서 상관계수를 낮추며 실제 복소 고유값 추적.',
'36–37초 대칭 모형으로 복귀, 37–40초 계수 1 신호 합성, 40–43초 강도 0–3.1에서 실제 최댓값 변화, 43–44초 이상치 강조.',
'44–46초 데이터와 주성분 방향, 46–48초 고유값 선을 에너지 준위로 회전, 48–50초 실제 첫 영점의 임계선 배치, 50–51초 메인 타이틀.']
def main():
 R.mkdir(parents=True,exist_ok=True)
 rng=np.random.default_rng(20261205);d={}
 def sym(n,kind='normal'):
  x=rng.normal(size=(n,n)) if kind=='normal' else rng.uniform(-np.sqrt(3),np.sqrt(3),(n,n)) if kind=='uniform' else rng.choice([-1.,1.],(n,n))
  return np.triu(x)+np.triu(x,1).T
 d['raw']=rng.normal(size=(6,6));d['sym6']=np.triu(d['raw'])+np.triu(d['raw'],1).T
 for n in [10,100,1000]:
  x=sym(n);d[f'heat{n}']=x[:10,:10];d[f'eig{n}']=np.linalg.eigvalsh(x/np.sqrt(n))
 for j in range(3):
  x=sym(1000);d[f'heat_trial{j}']=x[:10,:10];d[f'trial{j}']=np.linalg.eigvalsh(x/np.sqrt(1000))
 for kind in ['normal','uniform','binary']:
  x=sym(600,kind);d[kind]=np.linalg.eigvalsh(x/np.sqrt(600));d[f'heat_{kind}']=x[:10,:10]
 n=180;s=sym(n);g=rng.normal(size=(n,n));k=np.triu(g,1)-np.triu(g,1).T
 rhos=np.linspace(1,0,17);values=[]
 for rho in rhos:
  a=(np.sqrt((1+rho)/2)*s+np.sqrt((1-rho)/2)*k)/np.sqrt(n)
  # Restore a fixed variance-one diagonal throughout the correlated experiment.
  np.fill_diagonal(a,np.diag(s)/np.sqrt(n))
  z=np.linalg.eigvals(a).astype(complex)
  if values:
   _,order=linear_sum_assignment(abs(values[-1][:,None]-z[None,:]));z=z[order]
  else:z=z[np.argsort(z.real)]
  values.append(z)
 d['rhos']=rhos;d['ellipse']=np.array(values)
 n=260;w=sym(n)/np.sqrt(n);u=np.ones(n)/np.sqrt(n);ths=np.linspace(0,3.1,25)
 d['theta']=ths;d['spike']=np.array([np.linalg.eigvalsh(w+t*np.outer(u,u)) for t in ths]);d['wheat']=w[:8,:8];d['w']=w
 xx=rng.normal(size=2400);yy=rng.normal(size=2400);d['prod']=np.cumsum(xx*yy)/np.arange(1,2401);d['square']=np.cumsum(xx*xx)/np.arange(1,2401)
 d['cloud']=rng.multivariate_normal([0,0],[[1,.72],[.72,.7]],120)
 np.savez_compressed(R/'experiments.npz',**d)
 timing=[];manifest=[];start=0
 for i,(line,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  duration=end-start;sd=R/'scenes'/f'{i:02d}';shutil.copytree(ROOT/'longforms/_template/scenes/01_example',sd,dirs_exist_ok=True)
  timing.append(dict(id=i,start=start,end=end,text=line))
  manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=duration))
  (sd/'script.txt').write_text(line+'\n',encoding='utf-8')
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Intro\nclass Shot{i:02d}(Intro):\n index={i}\n",encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d} {name}\n\n## 목적과 주장\n{NAMES[i-1]}를 관찰한다.\n\n## 앞 장면과 연결\n'+('개별 원소에서 시작.' if i==1 else f'{NAMES[i-2]}의 마지막 카메라·대상을 이어받는다.')+f'\n\n## 확정 내레이션\n{line}\n\n사용자 확정 {start}–{end}초, {duration}초. 음원 미제공, 무음.\n\n## 화면과 애니메이션\n{plan}\n\n## 화면 텍스트\nvisuals.py의 해당 shot 메서드 참조. 수식·축·조건을 본문에, 원문을 하단 자막에 표시.\n\n## 시작·종료 상태\n동일 좌표의 이전 대상에서 다음 관찰 공간으로 이동. 마지막 타이틀도 51초 안에서 완성.\n\n## 수학적 조건\n평균 0, 분산 1. 대칭 쌍끼리 같은 변수, 다른 쌍 독립. 실제 고유값을 사용하며 히트맵은 큰 행렬의 일부. 상관 변화와 신호 변화는 고정 기초 난수 사용. 신호는 단위벡터 u와 양수 theta. 전체 밀도와 복소평면 점 배치를 구분. 반복 표본 평균은 기댓값과 구분. 에너지 준위는 개념도, 제타 영점은 실제 첫 8개이며 GUE 일치는 추측.\n',encoding='utf-8')
  start=end
 (R/'timing.json').write_text(json.dumps(dict(duration=51,source='user sentence end times',lines=timing),ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(LINES)+'\n',encoding='utf-8')
 (R/'master_script.md').write_text('# 0장. 무작위 행렬에서 발견되는 수학적 세계\n\n사용자 확정 7문장, 51초.\n\n'+'\n\n'.join(f'## {i+1}. {NAMES[i]} ({x["start"]}–{x["end"]}초)\n\n{x["text"]}' for i,x in enumerate(timing)),encoding='utf-8')
 def stamp(s):return f'00:00:{s:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(x["start"])} --> {stamp(x["end"])}\n{x["text"]}' for i,x in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch00\ntitle: "난수로 만든 행렬에서 발견하는 수학적 세계"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 print('Prepared 7 scenes / 51 seconds; actual spectra cached.',flush=True)
if __name__=='__main__':main()
