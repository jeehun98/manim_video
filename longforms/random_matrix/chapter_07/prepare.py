"""Exact narration and real Gaussian circular/elliptic spectra."""
import json
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent
LINES=[
'이번에는 행렬의 모든 원소를 표준정규분포에서 각각 독립적으로 선택하겠습니다.',
'대각선을 기준으로 서로 대칭되는 위치에 더 이상 동일한 값을 배치하지 않는 것입니다.',
'행렬을 루트 n으로 나누고 고유값을 구해 보겠습니다.',
'이제 고유값이 복소수로도 나타나므로 수직선이 아닌 복소평면 위에 표시하겠습니다.',
'행렬의 크기가 증가하면 고유값들은 원점을 중심으로 반지름이 1인 원판 내부를 균등하게 채우는 분포에 가까워집니다. 이것을 원형 법칙이라고 합니다.',
'이번에는 대칭 조건을 한 번에 제거하는 대신, 대칭되는 원소 사이의 상관관계를 점진적으로 감소시켜 보겠습니다.',
'각각의 원소는 여전히 동일한 정규분포를 따르지만, 두 원소 사이의 상관계수만 1에서 0으로 변화합니다.',
'행렬의 크기가 충분히 큰 경우 고유값들은 실수축에서 복소평면으로 퍼져 나가며 타원 형태의 영역을 채웁니다. 상관계수가 0이 되면 이 영역은 원판이 됩니다.',
'이러한 극한 분포를 설명하는 정리를 타원 법칙이라고 합니다.',
'난수 자체의 분포를 바꾸었을 때는 반원이 유지되었지만, 이번에는 난수 자체의 분포가 동일함에도 난수 사이의 관계를 변경하자 전혀 다른 형태의 분포가 나타났습니다.',
'그렇다면 행렬로부터 얻은 고유값들 사이에도 개별 확률분포만으로는 설명할 수 없는 관계가 존재할까요?']
ENDS=[5,10,13,19,28,35,41,50,54,65,72]
NAMES=['독립적인 모든 원소','대칭 복사의 해제','같은 정규화와 고유값','실수축에서 복소평면으로','원형 법칙','상관계수를 조절하기','같은 주변분포·다른 결합','실수축·타원·원판','타원 법칙','분포와 관계의 두 실험','고유값 사이의 관계에 대한 질문']
PLANS=['표준정규 입력과 실제5×5 독립 행렬, 모든25위치에 독립변수.', '실제 같은 상삼각 값을 유지한 대칭 행렬과 독립 행렬을 비교. 대칭 위치는 다른 독립값.', 'W=A/√n과 고유값 계산을 연결. 정규화는 그대로.', '실제 작은 iid 행렬의 복소 고유값과 켤레쌍을 복소평면에서 표시. 실수 행렬임을 명시.', 'n10,100,1000의 실제 고유값을 같은 단위 눈금과 단위원 경계에 표시. 원판 내부 균등 면적 밀도이며 반지름의 균등 아님.', 'X와Z를 고정하고 하삼각 Yρ=ρX+√(1−ρ²)Z로 변경, ρ1→.5→0.', '실제 독립 Gaussian X,Z 표본으로 결합 산점도를 변환. 이론적인 주변분포N(0,1)은 유지, 표본 상관은 이론ρ와 구분.', '고정 X,Z, 대각n1000의 실제ρ별 스펙트럼을 교차 페이드. 대응 없는 고유값들을 이어 붙인 가짜 궤적을 만들지 않음. 반지름1+ρ,1−ρ의 이론경계.', '0≤ρ<1 타원 경계와 면적밀도, ρ=0원판, ρ=1반원 끝점은 별도 구분.', '세 다른 입력→같은 반원 / 같은 정규입력→ρ1,.5,0의 다른 영역. 복습용 별도 내레이션 추가 없음.', '대칭 끝점의 실제 실수 고유값에서 중앙 연속10개로 관찰 확대. 실제 이웃 간격을 표시하고 질문으로 종료, 다음 장 번호·결과 없음.']
def main():
 rng=np.random.default_rng(42);d={};circular=[];elliptic=[]
 for n in [10,100,1000]:
  a=rng.standard_normal((n,n));w=a/np.sqrt(n);e=np.linalg.eigvals(w);d[f'circ_{n}']=e;d[f'raw_{n}']=a[:5,:5]
  assert np.isclose(np.sum(e),np.trace(w));assert all(np.min(np.abs(e-np.conj(z)))<1e-7 for z in e)
  circular.append(dict(n=n,real_count=int(np.sum(np.abs(e.imag)<1e-9)),max_radius=float(np.max(np.abs(e))),mean_radius_squared=float(np.mean(np.abs(e)**2))))
 n=1000;x=rng.standard_normal((n,n));z=rng.standard_normal((n,n));ix=np.triu_indices(n,1);u=np.triu(x,1);v=np.triu(z,1);diag=np.diag(np.diag(x));rhos=[1,.9,.75,.5,.25,0];d['rhos']=np.array(rhos)
 d['pair_x']=x[ix][:320];d['pair_z']=z[ix][:320]
 for j,rho in enumerate(rhos):
  a=u+(rho*u+np.sqrt(1-rho*rho)*v).T+diag;w=a/np.sqrt(n)
  e=np.linalg.eigvalsh(w).astype(complex) if rho==1 else np.linalg.eigvals(w)
  d[f'ell_{j}']=e;d[f'ellraw_{j}']=a[:5,:5]
  y=a[(ix[1],ix[0])];assert np.allclose(a[ix],u[ix]);assert np.allclose(np.diag(a),np.diag(x))
  if rho==1:assert np.allclose(a,a.T) and np.all(e.imag==0)
  assert all(np.min(np.abs(e-np.conj(t)))<1e-7 for t in e)
  elliptic.append(dict(rho=rho,theoretical_semiaxes=[1+rho,1-rho],sample_pair_correlation=float(np.corrcoef(x[ix],y)[0,1]),upper_mean=float(x[ix].mean()),lower_mean=float(y.mean()),upper_variance=float(x[ix].var()),lower_variance=float(y.var()),max_real=float(np.max(np.abs(e.real))),max_imag=float(np.max(np.abs(e.imag))),real_count=int(np.sum(np.abs(e.imag)<1e-9))))
 d['central']=d['ell_0'].real[495:505];assert np.all(np.diff(d['central'])>0)
 np.savez_compressed(R/'experiments.npz',**d)
 report=dict(seed=42,n_elliptic=1000,circular=circular,elliptic=elliptic,model='aij=Xij, aji=rho*Xij+sqrt(1-rho^2)*Zij for i<j; aii=Xii; X,Z iid N(0,1)',population_marginal='N(0,1) for every rho',population_pair_correlation='rho',ellipse_density='1/[pi*(1-rho^2)] for 0<=rho<1; rho=1 semicircle on real axis',points_are_actual_eigenvalues=True,no_eigenvalue_trajectory_claim=True,sources=['https://arxiv.org/abs/1208.5883','https://terrytao.wordpress.com/2010/03/14/254a-notes-8-the-circular-law/'])
 (R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';sd.mkdir(parents=True,exist_ok=True);timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8')
  (sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d}. {name}\n\n## 주장과 확정 내레이션\n{text}\n\n{start}–{end}초 ({end-start}초), 사용자 문장 종료 시각. 음원 미제공·무음.\n\n## 화면과 전환\n{plan}\n\n## 정확성·가독성\n실수 Gaussian 행렬. iid일 때도 실수 고유값이 일부 남고 비실수는 켤레쌍. 실제 작은 표본은 극한 경계 밖에도 존재할 수 있음. 원형 법칙은 원판에 대한 균등 면적밀도1/π. 대칭 위치의 독립 Gaussian쌍 사이 이론상관ρ, 서로 다른 쌍·대각은 독립. 모든 주변분포N(0,1), 대각분산1 고정. W=A/√n. 0≤ρ<1에서 타원 반축1+ρ,1−ρ 및 균등 면적밀도1/[π(1−ρ²)]. ρ=1은 퇴화 끝점이며 이차원밀도식을 대입하지 않고 실수축의 반원으로 표시. 같은 시각적 단위를 유지. 스냅샷 교차 페이드는 고유값 궤적이 아님. 원문 전체 자막과 본문 분리.\n',encoding='utf-8');start=end
 for filename,obj in [('timing.json',dict(duration=72,source='user sentence end times',lines=timing)),('manifest.json',manifest)]: (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'master_script.md').write_text('# 7장. 난수 사이의 관계를 바꾸면 어떻게 될까?\n\n'+'\n\n'.join(f'## {t["start"]}–{t["end"]}초\n\n{t["text"]}' for t in timing),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(t.replace('루트 n','루트 엔').replace(' 0',' 영').replace(' 1',' 일') for t in LINES)+'\n',encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t["start"])} --> {stamp(t["end"])}\n{t["text"]}' for i,t in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch07\ntitle: "원형 법칙과 타원 법칙"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 print(json.dumps(report['elliptic'],ensure_ascii=False),flush=True)
if __name__=='__main__':main()
