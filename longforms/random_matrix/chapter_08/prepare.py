"""Bulk spacing experiment and exact two-by-two gap geometry."""
import json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
LINES=[
'반원 분포에서 숫자를 독립적으로 선택하고 수직선 위에 나타내 보겠습니다.',
'그리고 정규분포에서 생성한 무작위 대칭행렬의 고유값들도 그 아래에 나타내겠습니다.',
'두 경우 모두 전체적인 분포는 반원 모양에 가깝지만, 두 숫자 사이의 간격을 비교하면 차이가 나타납니다.',
'각각의 숫자를 크기순으로 정렬한 뒤, 서로 이웃하는 숫자 사이의 간격을 측정해 보겠습니다.',
'위치에 따라 평균적인 간격이 달라지므로, 각각의 간격을 해당 위치에서의 평균적인 간격으로 나누어 비교하겠습니다.',
'독립적으로 선택한 숫자들에서는 작은 간격이 자주 등장하지만, 무작위 대칭행렬의 고유값에서는 두 고유값이 지나치게 가까이 등장하는 경우가 억제됩니다.',
'정규화된 간격의 분포를 그려 보면, 무작위 행렬에서는 간격이 0에 가까워질수록 확률밀도 역시 0에 가까워집니다.',
'마치 고유값들이 서로를 밀어내는 것처럼 보이는 이러한 현상을 고유값 반발이라고 합니다.',
'간단한 2행 2열의 무작위 대칭행렬에서 그 원리를 살펴보겠습니다.',
'대각 원소를 a와 c, 비대각 원소를 b라고 하면 두 고유값 사이의 간격은 a와 c의 차이의 제곱과 b의 제곱의 네 배를 더한 뒤 제곱근을 취한 값입니다.',
'따라서 두 고유값이 가까워지려면 a와 c의 차이뿐만 아니라 b의 값도 동시에 0에 가까워져야 합니다.',
'이를 평면 위에서 나타내면 두 변수가 동시에 원점 주변의 작은 영역 안에 들어와야 한다는 의미입니다.',
'독립적인 두 난수의 차이가 작은 경우보다 더 많은 조건을 만족해야 하므로, 고유값이 아주 작은 간격을 가지는 경우가 억제됩니다.',
'결국 고유값들은 동일한 행렬의 원소들에 의해 함께 결정되는 값입니다.',
'전체적인 분포가 동일하더라도 고유값들 사이의 통계적 관계는 전혀 다를 수 있는 것입니다.',
'그렇다면 이러한 무작위 행렬에 의도적으로 규칙적인 구조를 추가하면 어떤 변화가 나타날까요?']
ENDS=[4,10,17,22,29,38,45,51,55,66,72,78,86,91,97,102]
NAMES=['반원에서 독립 추출','같은 축의 행렬 고유값','전체 분포와 국소 간격','정렬과 이웃 간격','위치별 평균 간격 정규화','작은 간격의 빈도','간격 자체의 확률분포','고유값 반발','2×2 모형','정확한 고유값 간격 공식','두 조건이 동시에 필요','간격은 평면에서의 거리','길이와 면적의 확률 비교','함께 결정되는 고유값','같은 밀도·다른 통계 관계','규칙적 구조를 더하는 질문']
PLANS=['실제 반원 독립 표본을 동일 축에 배치한다.', '같은 n300 실수 Gaussian 대칭행렬의 실제 고유값을 아래 같은 눈금에 배치.', '150회 집계된 실제 전체 히스토그램과 첫 시행[-.15,.15]의 점을 함께 비교. 같은 국소 구간·같은 눈금.', '첫 시행 중앙 연속10개의 실제 정렬값·간격을 표시한다.', '반원 밀도에 따른 위치별 평균간격1/(nρsc(x))를 비교. s=nρsc(midpoint)Δ로 정규화. 모든 간격을1로 강제하지 않는다.', 'n300·150회 실제 bulk 간격 중s<.1,.2,.5의 비율을 비교한다.', '실제 두 간격 히스토그램, exp(−s) 및 Wigner surmise 근사곡선을 구분. 표시범위0~4 밖 데이터도 분모에 포함.', 's≈0의 확대 그래프와 통계적 반발 명칭. 물리적인 힘의 애니메이션이 아님.', '고차원 행렬에서 대칭2×2 기호모형으로 관찰을 전환.', '특성방정식→두 근→간격√((a−c)²+4b²)을 단계적으로 유도.', '행렬 원소 a,c,b를 조절하면 두 고유값과 간격도 실제 공식에 따라 변한다. a=c만으로는b가 남고, b=0만으로는a−c가 남는다.', 'u=a−c,v=2b에서 간격은원점까지거리. 실제 원소 조절과 연결.', '원점 주변 매끄럽고 양의 밀도라는 조건에서1차원구간은O(ε),2차원원판은O(ε²). 실제확률과 도형 면적 비율을 혼동하지 않음.', '같은 입력 a,b,c가 두 고유값을 함께 결정한다.', '같은 반원 극한과 다른 국소 간격통계를 병렬 비교.', 'W+θP의 규칙적인 행렬을 제시하고 질문으로 끝낸다. 결과·다음 장 번호를 예고하지 않음.']
def density(x):return np.sqrt(np.maximum(0,4-x*x))/(2*np.pi)
def spacing(values):
 v=np.sort(values);mask=(v[:-1]>=-1.5)&(v[1:]<=1.5);mid=(v[:-1]+v[1:])/2;return len(v)*density(mid[mask])*np.diff(v)[mask]
def main():
 rng=np.random.default_rng(42);n=300;xs=[];es=[];gs=[];hs=[];d={}
 for j in range(150):
  r=2*np.sqrt(rng.random(n));theta=rng.uniform(0,2*np.pi,n);x=r*np.cos(theta)
  upper=np.triu(rng.standard_normal((n,n)));a=upper+np.triu(upper,1).T;w=a/np.sqrt(n);e=np.linalg.eigvalsh(w)
  xs.append(x);es.append(e);gs.append(spacing(x));hs.append(spacing(e))
  if j==0:d['matrix']=a[:10,:10];d['first_x']=x;d['first_e']=e
 d.update(all_x=np.concatenate(xs),all_e=np.concatenate(es),spacing_x=np.concatenate(gs),spacing_e=np.concatenate(hs),bins=np.linspace(0,4,41),global_bins=np.linspace(-2.5,2.5,26))
 assert np.all(d['spacing_x']>0) and np.all(d['spacing_e']>0)
 assert abs(d['spacing_x'].mean()-1)<.03 and abs(d['spacing_e'].mean()-1)<.03
 comparisons=[]
 for t in [.1,.2,.5]:
  p=float(np.mean(d['spacing_x']<t));q=float(np.mean(d['spacing_e']<t));assert q<p;comparisons.append(dict(threshold=t,independent=p,matrix=q))
 # Verify the exact gap formula on random symmetric 2x2 matrices.
 abc=rng.standard_normal((1000,3));a,b,c=abc.T
 eigen=np.linalg.eigvalsh(np.stack([a,b,b,c],axis=1).reshape(-1,2,2));assert np.allclose(np.diff(eigen,axis=1).ravel(),np.sqrt((a-c)**2+4*b*b))
 np.savez_compressed(R/'experiments.npz',**d)
 report=dict(seed=42,n=n,trials=150,bulk=[-1.5,1.5],counts=[len(d['spacing_x']),len(d['spacing_e'])],mean_normalized_spacing=[float(d['spacing_x'].mean()),float(d['spacing_e'].mean())],small_gap_frequencies=comparisons,exact_gap_checks=1000,diagonal_variance=1)
 report.update(ensemble='real symmetric Wigner, diagonal and upper triangle iid N(0,1); not exact finite-n GOE',unfolding='n*rho_sc(midpoint)*(right-left); both points in bulk',wigner_surmise='(pi/2)*s*exp(-pi*s^2/4), comparison approximation; not exact large-n law',geometry='P(|X-Y|<eps)=Theta(eps); P(sqrt((a-c)^2+4b^2)<eps)=Theta(eps^2) for smooth positive densities near origin',source='https://www.lancaster.ac.uk/staff/schomeru/publications/schomerus2017random.pdf')
 (R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';sd.mkdir(parents=True,exist_ok=True);timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8');(sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d}. {name}\n\n## 주장·확정 내레이션\n{text}\n\n사용자'+f' 확정 {start}–{end}초 ({end-start}초). 음원 미제공·무음.\n\n## 화면과 연결\n{plan}\n\n## 정확성\n독립 반원 표본과 정규 대각·상삼각 iid 분산1인 실수 대칭 Wigner를 비교. 엄밀한 유한 n GOE와 다름. n300,150회, bulk 양 끝 모두[-1.5,1.5]에 있는 간격만 사용. midpoint 국소밀도로 정규화하며 모든 간격을1이나 등간격으로 만들지 않음. 지수곡선은독립 bulk 극한, Wigner surmise는비교용근사. 통계적 반발은 힘이 아님. 2×2 모형은정확한 간격 공식과 억제 원리이며 고차원간격법칙의완전한증명아님. u=a−c,v=2b. 원점주변매끄럽고양의밀도에서작은확률차수ε대ε². 기하학면적비율을실제확률로표시하지않음. 원문자막별도하단.\n',encoding='utf-8');start=end
 for filename,obj in [('timing.json',dict(duration=102,source='user sentence end times',lines=timing)),('manifest.json',manifest)]: (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'master_script.md').write_text('# 8장. 고유값들도 서로 독립적인 난수일까? — 고유값 반발\n\n'+'\n\n'.join(f'## {t["start"]}–{t["end"]}초\n\n{t["text"]}' for t in timing),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(t.replace('2행 2열','이 행 이 열').replace(' a',' 에이').replace(' b',' 비').replace(' c',' 씨').replace(' 0',' 영') for t in LINES)+'\n',encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t["start"])} --> {stamp(t["end"])}\n{t["text"]}' for i,t in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch08\ntitle: "고유값 반발"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8');print(json.dumps(report,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
