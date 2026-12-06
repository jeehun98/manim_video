"""PCA, centered sample covariance, GUE, and directly computed zeta zeros."""
import json,hashlib
from pathlib import Path
import numpy as np
import mpmath as mp
from scipy.integrate import quad
R=Path(__file__).resolve().parent
LINES=[
'실제 데이터에서는 의미 있는 정보와 무작위적인 변동이 함께 나타날 수 있습니다.',
'여러 변수를 반복해서 측정한 뒤 공분산행렬을 만들고, 그 고유값과 고유벡터를 분석하면 데이터가 어떤 방향으로 크게 변화하는지 알아낼 수 있습니다. 이것이 주성분 분석의 기본적인 아이디어입니다.',
'그런데 서로 독립적인 난수로만 데이터를 구성하더라도, 유한한 개수의 표본으로 공분산행렬을 계산하면 서로 다른 크기의 고유값들이 나타납니다.',
'아무런 특별한 관계가 없는 데이터에서도 특정한 방향이 중요한 것처럼 보일 수 있는 것입니다.',
'이러한 무작위 공분산행렬에서 나타나는 극한 고유값 분포를 설명하는 정리가 마르첸코 파스투르 법칙입니다.',
'이를 이용하면 순수한 무작위성만을 가정했을 때 예상되는 고유값의 범위를 구하고, 실제 데이터의 고유값과 비교하여 의미 있는 구조의 후보를 탐색할 수 있습니다.',
'양자역학에서는 또 다른 방식으로 무작위 행렬을 이용합니다.',
'복잡한 물리적 시스템의 에너지 준위는 해밀토니안이라는 연산자의 고유값으로 표현되지만, 수많은 입자가 상호작용하는 경우 그 연산자의 구조를 정확하게 알아내기는 어렵습니다.',
'위그너는 복잡한 원자핵의 에너지 준위를 연구하기 위해 이러한 연산자를 무작위 행렬로 모형화하는 접근을 시도했습니다.',
'개별 에너지 준위를 정확하게 계산하는 대신, 에너지 준위 사이의 간격과 같은 통계적 성질을 연구하는 것입니다.',
'그리고 전혀 다른 수학적 대상인 리만 제타함수의 영점에서도 무작위 행렬과 유사한 통계적 성질이 발견됩니다.',
'영점은 난수로 생성된 것이 아니라 하나의 수학적 함수에 의해 결정된 값입니다.',
'그런데 임계선 위의 영점들의 허수부 사이의 간격을 적절히 정규화하면, 복소 에르미트 무작위 행렬의 대표적인 모형인 가우스 유니터리 앙상블의 고유값 간격 통계와 매우 유사한 결과가 관찰됩니다.',
'이 연결은 수학적 추측과 수치 실험을 통해 연구되고 있으며, 아직 완전히 밝혀지지 않았습니다.',
'데이터 분석에서는 무작위 행렬을 기준으로 무작위성만으로 설명하기 어려운 구조를 탐색했습니다.',
'반면 물리학과 정수론에서는 복잡하거나 결정론적으로 정의된 대상의 통계적 성질을 이해하기 위한 모형으로 무작위 행렬을 사용합니다.',
'무작위성은 단순히 우리가 예측하지 못하는 대상을 나타내는 것이 아니라, 그 자체로 연구할 수 있는 수학적 구조를 가지며, 다른 복잡한 대상의 구조를 이해하는 도구가 될 수도 있는 것입니다.']
ENDS=[4,17,26,31,38,48,51,62,69,75,82,88,100,105,111,119,130]
NAMES=['정보와 잡음','공분산과 주성분','독립 잡음의 표본 공분산','표본에서 나타난 방향','마르첸코–파스투르 법칙','잡음 기준과 구조 후보','새로운 연구 대상','해밀토니안과 에너지','위그너의 통계적 모형','준위 간격의 통계','제타 영점으로','결정론적인 영점','GUE와 영점 간격 비교','아직 미완인 연결','구조 탐색의 기준','복잡한 대상의 통계 모형','무작위성 자체의 수학적 구조']
PLANS=['동일한 합성신호·독립잡음·관측값을 세 산점도로 비교. 실제관측데이터처럼표시하지않음.', '합성2차원관측값의표본평균제거→공분산→최대고유벡터방향·고유값. PCA의방향별분산.', '독립N(0,1) p300,m601,중심화 C=XcXcᵀ/(m−1)의 실제 고유값. 모집단공분산I와표본차이.', '독립2변수25표본의 표본공분산이만드는유한크기주성분. 모집단은등방성.', 'γ=p/(m−1)=.5, 실제잡음히스토그램과MP극한·양끝(1±√γ)². 위그너반원과다른모형.', '같은잡음의일방향모집단분산스파이크를넣은공분산의실제고유값. 경계밖은후보이며유의성증명아님.', '데이터분석에서복잡한물리대상의모형으로연구역할전환.', '입자상호작용개념도→모형Hamiltonian→실제모형의에너지준위, Hψ=Eψ. 실제원자핵계산아님.', '위그너의복잡한원자핵스펙트럼모형화. 대칭성·동일양자수의스펙트럼부분을모형화한다는조건.', '실수대칭모형의실제국소간격히스토그램과GOE근사곡선. 예측은개별에너지가아닌통계.', '에너지준위와ζ(s)=0의임계선점들을병렬표현. 일대일대응을뜻하지않음.', '수치계산한임계선영점과ζ(1/2+iγ)=0. 무작위생성이아님·모든영점임계선주장은별개.', '직접계산한영점간격과실제복소Hermitian GUE간격을각각정규화해히스토그램비교. GUE근사곡선은별도표시. GOE와혼동하지않음.', '제한된범위의증명·수치증거와일반GUE통계추측·미완인연결을구분. RH증명인상없음.', '데이터분석에서적합한잡음가정으로벗어나는구조후보탐색.', '물리학과정수론의관찰대상에대한통계모형역할, 모든대상이무조건같은통계라는주장없음.', '난수→행렬→극한분포·정보탐색·간격통계의세갈래로전체서사완결. 새로운정리나예고추가없음.']
def mp_density(x,g=.5):
 a,b=(1-np.sqrt(g))**2,(1+np.sqrt(g))**2
 return np.sqrt(np.maximum(0,(b-x)*(x-a)))/(2*np.pi*g*np.maximum(x,1e-15))
def sc_density(x):return np.sqrt(np.maximum(0,4-x*x))/(2*np.pi)
def main():
 rng=np.random.default_rng(20261210);d={};t=rng.standard_normal(140);signal=np.array([1.,.65])[:,None]*t;noise=rng.standard_normal((2,140))*.55;obs=signal+noise;obs-=obs.mean(axis=1,keepdims=True);cov=obs@obs.T/(obs.shape[1]-1);pe,pv=np.linalg.eigh(cov)
 d.update(signal=signal,noise=noise,observed=obs,pca_cov=cov,pca_e=pe,pca_v=pv)
 tiny=rng.standard_normal((2,25));tiny-=tiny.mean(axis=1,keepdims=True);tc=tiny@tiny.T/24;te,tv=np.linalg.eigh(tc);d.update(tiny=tiny,tiny_cov=tc,tiny_e=te,tiny_v=tv)
 p,m=300,601;x=rng.standard_normal((p,m));xc=x-x.mean(axis=1,keepdims=True);c=xc@xc.T/(m-1);ce=np.linalg.eigvalsh(c);u=np.ones(p)/np.sqrt(p);ys=xc+(np.sqrt(5)-1)*np.outer(u,u@xc);cs=ys@ys.T/(m-1);se=np.linalg.eigvalsh(cs)
 d.update(cov_noise=c[:10,:10],cov_signal=cs[:10,:10],noise_e=ce,signal_e=se,x_block=xc[:8,:12],mp_bins=np.linspace(0,6.5,66))
 g=.5;a,b=(1-np.sqrt(g))**2,(1+np.sqrt(g))**2;assert np.isclose(quad(lambda v:mp_density(v),a,b)[0],1);assert ce.min()>0
 gs=[];n=300
 for j in range(100):
  z=(rng.standard_normal((n,n))+1j*rng.standard_normal((n,n)))/np.sqrt(2);h=(z+z.conj().T)/np.sqrt(2*n);e=np.linalg.eigvalsh(h);mask=(e[:-1]>=-1.5)&(e[1:]<=1.5);mid=(e[:-1]+e[1:])/2;gs.append(n*sc_density(mid[mask])*np.diff(e)[mask])
  if j==0:d['gue_h']=h[:8,:8];d['gue_e']=e
 d['gue_spacing']=np.concatenate(gs);old=np.load(R.parent/'chapter_08'/'experiments.npz');d['goe_spacing']=old['spacing_e'];d['energy_e']=old['first_e'];d['hamiltonian']=old['matrix'][:8,:8]/np.sqrt(300);d['spacing_bins']=np.linspace(0,4,33)
 # Independent deterministic zero computation; no random generator used here.
 zfile=R/'computed_zeros.npy'
 if zfile.exists():zeros=np.load(zfile)
 else:
  vals=[]
  for k in range(1001,6002):
   try:
    z=float(mp.fp.zetazero(k).imag)
    if abs(mp.fp.siegelz(z))>1e-5:raise ArithmeticError('root residual')
   except Exception:
    with mp.workdps(25):z=float(mp.zetazero(k).imag)
   vals.append(z)
   if k%1000==0:print('Computed zero',k,flush=True)
  zeros=np.array(vals);np.save(zfile,zeros)
 assert len(zeros)==5001 and np.all(np.diff(zeros)>0)
 root_errors=[]
 with mp.workdps(25):
  for j in np.linspace(0,5000,12,dtype=int):root_errors.append(float(abs(mp.zeta(mp.mpc(.5,zeros[j])))))
 assert max(root_errors)<1e-7
 mid=(zeros[:-1]+zeros[1:])/2;zs=np.diff(zeros)*np.log(mid/(2*np.pi))/(2*np.pi)
 d['zeros']=zeros;d['zeta_spacing']=zs
 np.savez_compressed(R/'experiments.npz',**d)
 report=dict(seed=20261210,synthetic_data=True,pca_variance=pe.tolist(),independent_2d_cov_eigenvalues=te.tolist(),covariance=dict(p=p,m=m,centered=True,denominator=m-1,gamma=g,population_noise='I',mp_support=[a,b],sample_extremes=[float(ce[0]),float(ce[-1])],structured_population_variance=5,structured_sample_max=float(se[-1])),gue=dict(n=300,trials=100,complex_hermitian=True,spacing_count=len(d['gue_spacing']),spacing_mean=float(d['gue_spacing'].mean())),zeta=dict(indices=[1001,6001],count=len(zeros),spacing_count=len(zs),zero_computation='mpmath.fp.zetazero, root residual check, mp fallback; 12 roots rechecked at 25 digits',max_zeta_residual=max(root_errors),spacing_mean=float(zs.mean()),unfolding='(gamma_next-gamma)*log(mid/(2*pi))/(2*pi)',sha256=hashlib.sha256(zeros.tobytes()).hexdigest()),statuses=dict(mp='theorem under stated iid covariance assumptions',wigner_nuclear='statistical model, not detailed nuclear energy prediction',zeta_gue='numerical evidence and conjectures; full spacing correspondence not proved'),sources=['https://www.math.univ-toulouse.fr/~fchapon/files/RMT.pdf','https://www.cpt.univ-mrs.fr/~verga/pdfs/Wigner-1967ve.pdf','https://web.williams.edu/Mathematics/sjmiller/public_html/ntprob19/handouts/computational/Odlyzko_DistrSpacingsZerosZeta.pdf'])
 (R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';sd.mkdir(parents=True,exist_ok=True);timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8');(sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d}. {name}\n\n## 확정 내레이션\n{text}\n\n사용자 확정 {start}–{end}초 ({end-start}초), 음원 미제공·무음.\n\n## 화면과 전환\n{plan}\n\n## 정확성\n실제데이터가아닌합성예시와실제수치계산을구분. 공분산은평균제거·분모m−1,MP비율p/(m−1)=.5와분산1,독립표본가정. 경계밖표본고유값은구조후보일뿐자동유의성증명아님. Hamiltonian은대칭모형예시,물리적양자수·대칭성에따라앙상블이달라짐. GUE는복소Hermitian이며실수GOE와간격법칙을혼동하지않음. 영점은직접계산한임계선위1001~6001번째표본. 모든비자명영점의임계선상존재나GUE간격추측이증명됐다는표현없음. 제타와에너지준위의일대일대응없음. GUEsurmise는근사비교곡선이며실제표본히스토그램과구분. 원문자막하단독립영역.\n',encoding='utf-8');start=end
 for filename,obj in [('timing.json',dict(duration=130,source='user sentence end times',lines=timing)),('manifest.json',manifest)]: (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'master_script.md').write_text('# 10장. 무작위 행렬을 연구하는 이유\n\n'+'\n\n'.join(f'## {t["start"]}–{t["end"]}초\n\n{t["text"]}' for t in timing),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(LINES)+'\n',encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t["start"])} --> {stamp(t["end"])}\n{t["text"]}' for i,t in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch10\ntitle: "무작위 행렬을 연구하는 이유"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8');print('Prepared 17 shots / 130 seconds; MP/GUE/zeta checked.',flush=True)
if __name__=='__main__':main()
