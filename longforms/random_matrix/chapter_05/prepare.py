"""User-confirmed narration and reproducible Gaussian/path experiments."""
import json,shutil,itertools,math
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.integrate import quad
R=Path(__file__).resolve().parent;ROOT=R.parents[2]
LINES=[
'평균이 0이고 분산이 1인 정규분포에서 두 개의 숫자를 독립적으로 선택하고 서로 곱하는 과정을 반복해 보겠습니다.',
'계산 결과의 평균은 점점 0에 가까워집니다.',
'반면 하나의 숫자를 선택하고 자기 자신과 곱하는 과정을 반복하면 평균은 1에 가까워집니다. 독립적인 두 난수의 곱과 동일한 난수의 제곱은 서로 다른 통계적 성질을 가지는 것입니다.',
'이 차이를 행렬의 네 번째 모멘트에서 살펴보겠습니다.',
'정규화하기 전 행렬의 각 원소를 그래프 위에서 두 점을 연결하는 값으로 표현하겠습니다. 행렬이 대칭이므로 어느 방향으로 연결을 통과하더라도 동일한 난수가 사용됩니다.',
'행렬 곱셈의 각 항은 그래프 위에서 연속해서 이동하면서 연결에 부여된 값들을 곱하는 것으로 해석할 수 있습니다.',
'따라서 행렬의 네제곱에 대한 대각합은 네 번 이동하여 출발점으로 돌아오는 모든 경로의 가중치 합으로 표현됩니다.',
'서로 다른 네 점을 순서대로 방문하고 돌아오는 경로에서는 독립적인 네 난수가 곱해지므로 기댓값은 0입니다.',
'반면 세 점을 방문하고 지나온 길을 그대로 되돌아오는 경로에서는 두 난수가 각각 두 번씩 사용되므로 기댓값은 1입니다.',
'두 점 사이를 네 번 반복해서 이동하는 경로도 기댓값이 0이 아니지만, 행렬의 크기가 증가할 때 세 점을 이용하는 경로의 개수가 더 빠르게 증가합니다.',
'정규화된 행렬의 네 번째 모멘트에서는 전체 경로의 합을 n의 세제곱으로 나누게 됩니다. 따라서 세 점을 방문하고 두 연결을 각각 두 번씩 통과하는 경로들이 극한에서 지배적으로 기여합니다.',
'이러한 경로에는 두 가지 구조가 있습니다. 첫 번째는 한 점을 방문하고 돌아온 뒤 다른 점을 방문하는 것이고, 두 번째는 두 점을 연속해서 방문한 뒤 되돌아오는 것입니다.',
'따라서 네 번째 모멘트의 기댓값은 2에 가까워집니다. 같은 방법으로 여섯 번째와 여덟 번째 모멘트의 극한값은 각각 5와 14가 됩니다.',
'이 숫자들은 카탈란 수라고 불리는 수열이며, 반원 분포의 짝수 차수 모멘트와 일치합니다. 홀수 차수의 모멘트는 극한에서 0이 됩니다.',
'그리고 행렬의 크기가 증가할 때 모멘트의 확률적 변동도 작아진다는 사실을 이용하면, 개별 무작위 행렬에서도 고유값 분포가 반원에 가까워지는 이유를 설명할 수 있습니다.',
'결국 수많은 난수의 곱 중에서 독립성에 의해 사라지는 항과 반복에 의해 남는 항을 구분하는 과정에서 반원 분포의 수학적 구조가 나타난 것입니다.']
ENDS=[7,10,22,25,36,43,49,56,64,73,85,95,103,112,122,132]
NAMES=['독립적인 두 난수','곱의 누적 평균','한 번 뽑아 두 번 사용','네 번째 모멘트','대칭행렬과 무방향 연결','행렬 곱과 연속 이동','네 번 이동한 닫힌 경로','독립적인 네 연결','두 연결을 두 번씩','기댓값과 경로 개수','정규화와 기여도','두 가지 지배적 구조','2·5·14개의 구조','카탈란 수와 반원 모멘트','기댓값 주변의 집중','경로의 선별에서 반원으로']
PLANS=['정규분포에서 독립 추출한 실제 X,Y 표본과 곱을 여러 번 갱신한다.', '실제 곱의 양수·음수 막대와 누적 평균0의 관계를 표시한다.', '독립 추출과 하나의 값 복제를 구분한 뒤 실제 10000회 누적 평균 곡선을 비교한다.', '네 원소 곱과 m4(W)를 연결한다.', '4×4 행렬 원소와 무방향 연결의 대응. 대칭 위치는 같은 색·같은 변수, 대각은 고리.', '1→2→3의 이동과 a12 a23을 단계별로 연결한다.', '네 번 이동하여 출발점으로 복귀, 대각합 전체 합을 표시한다.', '네 연결은 서로 다른 독립 변수. 기댓값0으로 사라짐을 수식으로 명시한다.', '1→2→3→2→1에서 X,Y를 각각 두 번 사용한다.', '두 점·세 점 한 구조의 배치 개수 n²,n³와 Gaussian fourth moment3을 비교한다.', 'W=A/√n에서 1/n³을 유도. n10→100→1000에서 구조별 기여도 변화.', '두 rooted tree walk를 나란히 네 단계로 이동하여 각각 기여1.', '자동 생성한 정확한 Dyck 경로2,5,14개를 제시한다.', 'C0..4와 반원 밀도·모멘트 표·홀수 대칭 상쇄를 연결한다.', 'n10,30,100,300 각각100회 실제 m4 점과 평균±표준편차. 분산 감소를 확인한다.', '카메라를 축소하여 난수·행렬·경로·카탈란 수·반원을 하나의 작업 공간에서 정리한다. 다음 장 예고 없음.']
def dyck(r):
 out=[]
 def visit(u,d,p):
  if u==d==r:out.append(p);return
  if u<r:visit(u+1,d,p+[1])
  if d<u:visit(u,d+1,p+[-1])
 visit(0,0,[]);return out
def expectation(path):
 counts=Counter(tuple(sorted(e)) for e in zip(path,path[1:]));v=1
 for k in counts.values():
  if k%2:return 0
  v*=math.prod(range(1,k,2))
 return v
def main():
 rng=np.random.default_rng(42);x=rng.standard_normal(10000);y=rng.standard_normal(10000);steps=np.arange(1,10001)
 d=dict(x=x,y=y,mean_xy=np.cumsum(x*y)/steps,mean_x2=np.cumsum(x*x)/steps)
 rng=np.random.default_rng(2026);stats=[]
 for n in [10,30,100,300]:
  vals=[]
  for _ in range(100):
   upper=np.triu(rng.standard_normal((n,n)));w=(upper+np.triu(upper,1).T)/np.sqrt(n);w2=w@w;vals.append(float(np.sum(w2*w2)/n))
  d[f'm4_{n}']=np.array(vals);stats.append(dict(n=n,mean=float(np.mean(vals)),sd=float(np.std(vals)),variance=float(np.var(vals))))
 d['matrix']=w[:10,:10]*np.sqrt(300)
 for r in [2,3,4]:d[f'dyck{r}']=np.array(dyck(r));assert len(dyck(r))==[1,1,2,5,14][r]
 enumerated=[]
 for n in range(1,7):
  total=sum(expectation([i,j,k,l,i]) for i,j,k,l in itertools.product(range(n),repeat=4))
  # Includes all diagonal loops and repeated vertices, not just the illustrated families.
  assert total==2*n**3+n**2
  enumerated.append(dict(n=n,expected_trace4=total,expected_m4=total/n**3))
 integrals=[quad(lambda z:z**k*np.sqrt(max(0,4-z*z))/(2*np.pi),-2,2,epsabs=1e-10)[0] for k in range(9)]
 assert np.allclose(integrals,[1,0,1,0,2,0,5,0,14]);assert stats[-1]['sd']<stats[0]['sd']/10
 assert abs(d['mean_xy'][-1])<.04 and abs(d['mean_x2'][-1]-1)<.04
 np.savez_compressed(R/'experiments.npz',**d)
 report=dict(seed_products=42,product_trials=10000,final_mean_xy=float(d['mean_xy'][-1]),final_mean_x2=float(d['mean_x2'][-1]),seed_matrices=2026,matrix_trials=100,matrix_stats=stats,full_walk_enumeration=enumerated,exact_E_m4='2+1/n (independent upper triangle N(0,1), including diagonal)',semicircle_moments=integrals,dyck_counts=[2,5,14],source='https://terrytao.wordpress.com/2010/02/02/254a-notes-4-the-semi-circular-law/')
 (R/'numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';sd.mkdir(parents=True,exist_ok=True)
  timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d}. {name}\n\n## 주장과 확정 내레이션\n{text}\n\n{start}–{end}초 ({end-start}초), 사용자 문장 종료 시각. 무음.\n\n## 화면과 전환\n{plan}\n\n## 정확성·가독성\n대각 및 상삼각 독립 N(0,1), 실수 대칭 A, W=A/√n. 같은 무방향 연결은 같은 난수. 기댓값0은 개별 표본값0과 다르다. 경로 개수는 구조 하나당 배치 수이며 대각 고리 등 유한 n 항을 모두 열거한 식으로 혼동하지 않는다. 두 지배 구조의 합은 극한2. m4의 전체 유한 n 기댓값은 이 모형에서2+1/n. Dyck 상승은 새 연결·하강은 복귀. 모든 차수의 모멘트 수렴과 변동 제어가 분포 수렴의 근거이며 일부 차수의 일치만으로 결론내리지 않는다. 실험 오차막대는 평균±표준편차. 전체 원문 자막은 하단 독립 영역.\n',encoding='utf-8');start=end
 for filename,obj in [('timing.json',dict(duration=132,source='user sentence end times',lines=timing)),('manifest.json',manifest)]:
  (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(t.replace('n의','엔의') for t in LINES)+'\n',encoding='utf-8')
 (R/'master_script.md').write_text('# 5장. 무작위 값들은 어떻게 서로 상쇄되는가?\n\n'+'\n\n'.join(f'## {t["start"]}–{t["end"]}초\n\n{t["text"]}' for t in timing),encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(t["start"])} --> {stamp(t["end"])}\n{t["text"]}' for i,t in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch05\ntitle: "무작위 값들은 어떻게 서로 상쇄되는가?"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 print(json.dumps(stats,ensure_ascii=False),flush=True)
if __name__=='__main__':main()
