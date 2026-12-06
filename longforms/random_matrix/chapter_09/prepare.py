"""Rank-one additive Gaussian Wigner experiment; exact narration timing."""
import json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
LINES=[
'모든 원소가 1인 행렬을 만들고, 그 원소들을 모두 행렬의 차원인 n으로 나누겠습니다.',
'이 행렬을 벡터에 곱하면 벡터의 모든 원소에 대한 평균이 계산되고, 그 값이 모든 위치에 동일하게 배치됩니다.',
'이 행렬은 하나의 고유값이 1이고 나머지 고유값들은 모두 0이므로, 하나의 방향에 대한 정보만 담고 있다고 볼 수 있습니다.',
'이제 이 행렬에 어떤 수를 곱한 뒤 정규화된 무작위 대칭행렬에 더하겠습니다. 이 수를 삽입하는 정보의 강도라고 생각해 보겠습니다.',
'정보의 강도가 작을 때에는 기존의 반원 분포와 뚜렷한 차이를 발견하기 어렵습니다.',
'하지만 정보의 강도를 점차 증가시키면 대부분의 고유값이 반원 분포를 유지하는 가운데, 가장 큰 고유값이 분포의 경계에서 분리되기 시작합니다.',
'지금 사용하는 정규화된 위그너 행렬 모형에서는 행렬의 크기가 커질수록 정보의 강도가 1을 넘을 때 이러한 분리가 나타납니다.',
'흥미롭게도 이 고유값에 대응하는 고유벡터의 방향 역시 정보의 강도가 증가할수록 우리가 삽입했던 방향과 점점 가까워집니다.',
'따라서 고유값은 특정한 구조가 존재한다는 단서가 될 수 있고, 고유벡터를 통해 그 구조가 어떤 방향으로 나타나는지도 추정할 수 있습니다.',
'다만 정보가 존재하더라도 무작위성에 비해 충분히 강하지 않다면, 이와 같은 고유값 분석만으로는 그 정보를 뚜렷하게 발견하기 어렵습니다.',
'무작위성의 구조를 알고 있다는 것은 정보를 발견하기 위한 기준뿐만 아니라, 정보를 발견할 수 있는 조건까지 연구할 수 있다는 의미입니다.']
ENDS=[5,12,19,28,33,42,50,58,67,75,83]
NAMES=['평균 투영행렬','벡터의 평균을 모든 위치에','한 방향만 남기는 투영','무작위성과 방향 정보의 합','작은 정보 강도','경계에서 분리되는 고유값','점근적 임계점','고유벡터와 삽입 방향','구조의 존재와 방향','약한 정보의 스펙트럼 한계','검출 기준과 검출 조건']
PLANS=['3×3 모든1 행렬을1/3으로 나누고 일반 n 식으로 연결.', 'x=(1,4,−2)를 실제 곱해(1,1,1)로. 입력값과 평균을 같은 막대축에서 비교.', 'u=1/√n 1, P=uuᵀ. 평면 n2에서 실제 직교투영, Pu=u 및 Pz=0(z⊥u). 고유값1과n−1개의0.', '고정 W와θP를 합한 실제Mθ 히트맵을 θ별로 갱신. 모든 원소의 변화는θ/n.', '실제 동일 W의θ0,.5 스펙트럼 비교. 공통 축과 반원밀도.', 'θ.5→1→1.5→2→3의 실제 스펙트럼·최대고유값·히트맵을 함께 갱신. n1000 고정, 극한경계2 표시.', '이론 λmax→2(θ≤1),θ+1/θ(θ>1)의 곡선과 실제계산점 구분. 유한 n에서 정확히θ1에갑자기분리된다고표현하지않음.', '실제u와최대고유벡터v의부호정렬후제곱내적및각도표시. 고차원각도보존2차원표현, 수직방향은변할수있음.', '실제θ3의분리된고유값과고유벡터정렬·첫24성분을병렬표시. 고유값=존재단서,고유벡터=방향추정.', '같은정보방향·양의θ를유지하며θ3→1.5→.7로감소. 정보는존재, 극한분리는없음. 최고고유쌍분석의한계로범위를제한.', '무작위성의경계라는검출기준과θ1이라는모형의점근조건을연결하며완결. 실제데이터나공분산등새개념·다음장예고없음.']
def main():
 rng=np.random.default_rng(42);n=1000;upper=np.triu(rng.standard_normal((n,n)));w=(upper+np.triu(upper,1).T)/np.sqrt(n);u=np.ones(n)/np.sqrt(n);p=np.outer(u,u);thetas=np.linspace(0,4,41);spectra=[];vectors=[];overlaps=[];angles=[];residual=[]
 for theta in thetas:
  m=w+theta*p;e,v=np.linalg.eigh(m);v=v[:,-1]
  if np.dot(u,v)<0:v=-v
  assert np.isclose(np.linalg.norm(v),1)
  alpha=float(np.clip(u@v,0,1));spectra.append(e);vectors.append(v);overlaps.append(alpha**2);angles.append(float(np.degrees(np.arccos(alpha))));residual.append(float(np.linalg.norm(m@v-e[-1]*v)))
 assert max(residual)<1e-10 and np.allclose(p@u,u) and np.allclose(p@p,p)
 p3=np.ones((3,3))/3;x=np.array([1.,4.,-2.]);assert np.allclose(p3@x,[1,1,1]);assert np.allclose(np.linalg.eigvalsh(p3),[0,0,1])
 d=dict(theta=thetas,spectra=np.array(spectra),vectors=np.array(vectors),overlap=np.array(overlaps),angle=np.array(angles),w=w[:10,:10],u=u,bins=np.arange(-2.5,4.5001,.2));np.savez_compressed(R/'experiments.npz',**d)
 report=dict(seed=42,n=n,theta_grid=thetas.tolist(),same_noise_matrix_for_all_theta=True,diagonal_variance=1,projection_rank=1,projection_idempotent=True,projection_example=[1,1,1],max_eigenpair_residual=max(residual),top_eigenvalues=d['spectra'][:,-1].tolist(),squared_overlap=overlaps,angle_degrees=angles,theoretical_top='2 for 0<=theta<=1; theta+1/theta for theta>1',theoretical_squared_overlap='0 for 0<=theta<=1; 1-1/theta^2 for theta>1',scope='positive rank-one additive spike; asymptotic top-eigenpair analysis, not all detection procedures',source='https://arxiv.org/abs/0910.2120')
 (R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';sd.mkdir(parents=True,exist_ok=True);timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8');(sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d}. {name}\n\n## 주장·확정 내레이션\n{text}\n\n사용자 확정 {start}–{end}초 ({end-start}초). 음원미제공·무음.\n\n## 화면과 전환\n{plan}\n\n## 정확성\nP=11ᵀ/n=uuᵀ,u=1/√n1,단위길이. P²=P,Pu=u,rank1. W는대각및상삼각독립N(0,1)실수대칭을√n으로정규화. θ≥0,같은W사용. Mθ=W+θP. 유한n표본과점근적극한구분. 최대고유값2와θ+1/θ, 제곱내적0과1−1/θ²의극한은θ1에서분기. rank1교란은경험적전체분포의극한을바꾸지않음. 유한n에서θ1이하에도최대고유값은2와다를수있고내적은정확히0아님. v의부호는uᵀv≥0로선택. 2차원화살표는고차원각도보존표현이며실제고정평면궤적아님. 약한정보검출의한계는현재최대고유쌍분석에관한것이며모든추정법의불가능성을주장하지않음. 원문전체자막과본문분리.\n',encoding='utf-8');start=end
 for filename,obj in [('timing.json',dict(duration=83,source='user sentence end times',lines=timing)),('manifest.json',manifest)]: (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'master_script.md').write_text('# 9장. 무작위 행렬에 규칙적인 정보를 삽입하면 어떻게 될까?\n\n'+'\n\n'.join(f'## {t["start"]}–{t["end"]}초\n\n{t["text"]}' for t in timing),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(t.replace(' n',' 엔').replace(' 1',' 일').replace(' 0',' 영') for t in LINES)+'\n',encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t["start"])} --> {stamp(t["end"])}\n{t["text"]}' for i,t in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch09\ntitle: "정보 삽입과 검출 조건"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8');print('Prepared 41 actual n1000 spectra/eigenvectors; residual',max(residual),flush=True)
if __name__=='__main__':main()
