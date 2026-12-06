"""Confirmed 91-second narration, trace identities, and expectation checks."""
import json,shutil
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[2]
LINES=[
'무작위 행렬을 생성할 때마다 각각의 고유값은 달라집니다. 하지만 우리는 특정한 고유값의 위치보다 전체 분포에 관심이 있습니다.',
'따라서 고유값들의 평균이나 제곱 평균과 같은 통계적 성질을 직접 알아낼 수 있는 방법을 찾아보겠습니다.',
'행렬의 대각선 위에 위치한 원소들을 모두 더한 값을 대각합이라고 합니다.',
'행렬의 대각합은 모든 고유값을 더한 값과 일치합니다. 예를 들어 지금 보이는 행렬에서는 대각합이 4이며, 두 고유값인 1과 3을 더해도 동일한 값을 얻습니다.',
'행렬을 제곱하면 각각의 고유값도 제곱되므로, 행렬의 제곱에 대한 대각합은 고유값들의 제곱 합과 일치합니다.',
'이러한 관계는 더 높은 거듭제곱에서도 성립합니다.',
'따라서 행렬의 거듭제곱에 대한 대각합을 고유값의 개수로 나누면, 고유값을 직접 구하지 않고도 각각의 거듭제곱에 대한 평균을 얻을 수 있습니다. 이것을 고유값 분포의 모멘트라고 합니다.',
'첫 번째 모멘트는 분포의 평균을, 두 번째 모멘트는 원점으로부터 퍼져 있는 정도를 제곱 거리의 관점에서 나타냅니다.',
'정규화하기 전의 무작위 대칭행렬을 제곱하고 대각합을 구해 보겠습니다.',
'행렬이 대칭이므로 이 값은 모든 원소를 각각 제곱한 뒤 더한 값과 일치합니다.',
'각 원소의 제곱에 대한 기댓값은 1이고, 원소는 모두 n의 제곱 개이므로, 전체 고유값의 제곱 평균에 대한 기댓값은 n입니다.',
'하지만 행렬의 모든 원소를 루트 n으로 나누면 이러한 기댓값은 행렬의 크기와 관계없이 1이 됩니다. 이것이 앞에서 사용했던 정규화의 수학적 이유입니다.',
'그렇다면 더 높은 차수의 모멘트에서는 난수들이 어떤 방식으로 결합되어 있을까요?']
ENDS=[7,14,18,28,36,39,51,59,63,68,76,86,91]
NAMES=['개별 결과와 전체 분포','분포의 통계적 정보','주대각선과 대각합','대각합과 고유값의 합','행렬과 고유값의 제곱','거듭제곱의 일반화','합을 평균으로: 모멘트','평균과 원점 기준 제곱 거리','대칭행렬의 제곱','행과 열에서 원소의 제곱으로','두 번째 모멘트의 기댓값','정규화의 수학적 이유','고차 모멘트의 곱셈']
PLANS=[
'0–4초 실제 반복 표본의 중앙 고유값을 비교, 4–7초 전체 경험적 히스토그램으로 관찰 확대.',
'7–10초 평균과 제곱평균을 구분, 10–14초 행렬에서 통계적 정보로 직접 연결하는 질문.',
'14–16초 5×5 행렬의 주대각선만 강조, 16–18초 원소를 덧셈식으로 복사해 Trace 정의.',
'18–22초 A=[[2,1],[1,2]]와 고유값1,3을 나란히, 22–26초 2+2와1+3을 동시에 계산, 26–28초 두 경로가4로 일치.',
'28–31초 A²=[[5,4],[4,5]], 31–34초 고유값1,3→1,9, 34–36초 대각합과 제곱합10.',
'36–39초 1·2차에서 k차 대각합 공식으로 일반화.',
'39–43초 양변을 n으로 나누기, 43–47초 두 계산 경로를 평균으로 연결, 47–51초 모멘트 명칭과 공식.',
'51–55초 원점과 각 고유값 거리, 55–59초 평균0을 유지하면서 퍼짐만 확대하고 실제 제곱평균 수치를 계산.',
'59–63초 기호 대칭3×3 행렬의 대각 곱셈만 선택.',
'63–65초 첫 행과 첫 열 대응, 65–68초 대칭 위치의 곱이 제곱이 되어 전체 원소 제곱합으로.',
'68–71초 평균0·분산1이면 E[aij²]=1, 71–74초 n²개의 위치 합의 기댓값, 74–76초 n으로 나누어 n.',
'76–80초 정규화 계수가 제곱되면1/n, 80–83초 기댓값n→1, 83–86초 여러 n의 이론값과 실제 표본값을 구분.',
'86–88초 m2에서m4, 88–91초 닫힌 인덱스 곱 wij wjk wkl wli에 집중. 그래프·다음 편 예고 없음.']
def main():
 a=np.array([[2.,1.],[1.,2.]]);d={'a':a,'a2':a@a,'spread':np.array([-1.8,-1.2,-.6,-.2,.2,.6,1.2,1.8])}
 old=np.load(R.parent/'chapter_03'/'experiments.npz')
 for n in [5,10,50,100]:d[f'm{n}']=old[f'm{n}'];d[f'e{n}']=old[f'e{n}']
 for j in range(3):d[f'trial{j}']=old[f'trial{j}'][:10,:10];d[f'tspec{j}']=old[f'tspec{j}']
 d['bins']=old['bins']
 # Monte Carlo checks use elementwise squares, not an eigensolver.
 rng=np.random.default_rng(20261208);mc=[]
 for n in [10,50,100]:
  values=[]
  for _ in range(200):
   upper=np.triu(rng.standard_normal((n,n)));x=upper+np.triu(upper,1).T;values.append(float(np.sum(x*x)/n))
  mc.append([n,float(np.mean(values)),float(np.mean(values)/n)])
 d['mc']=np.array(mc);np.savez_compressed(R/'experiments.npz',**d)
 identities=[]
 for k in range(1,5):
  tr=float(np.trace(np.linalg.matrix_power(a,k)));assert np.isclose(tr,1+3**k)
  identities.append(dict(k=k,trace=tr,spectral_sum=1+3**k,moment=tr/2))
 for n in [5,10,50,100]:
  x=d[f'm{n}'];assert np.allclose(np.trace(x@x),np.sum(x*x));assert np.allclose(np.sum(d[f'e{n}']**2),np.sum(x*x))
 assert all(abs(v[2]-1)<.04 for v in mc)
 (R/'numerical_verification.json').write_text(json.dumps(dict(trace_identities=identities,symmetric_square_identity=True,monte_carlo_trials=200,monte_carlo=mc,theoretical_E_m2_raw='n',theoretical_E_m2_normalized=1,off_diagonal_entries_counted_twice=True),indent=2),encoding='utf-8')
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';shutil.copytree(ROOT/'longforms/_template/scenes/01_example',sd,dirs_exist_ok=True)
  timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d} {name}\n\n## 목적과 주장\n{name}를 관찰한다.\n\n## 앞 장면과 연결\n행렬과 스펙트럼의 두 계산 경로를 같은 작업 공간에서 연결한다.\n\n## 확정 내레이션\n{text}\n\n사용자 확정 {start}–{end}초, {end-start}초. 음원 미제공.\n\n## 화면·애니메이션\n{plan}\n\n## 화면 텍스트\nvisuals.py 해당 shot 메서드. 주대각선, 모멘트, 기댓값과 표본값을 명시하고 원문 자막은 하단 별도 영역.\n\n## 시작·종료 상태\n앞 장의 고유값 관찰에서 시작해 마지막은 네 원소의 닫힌 인덱스 곱으로 확대.\n\n## 정확성\n실수 대칭행렬. Tr(A^k)=sum(lambda_i^k), 모멘트는 n으로 나눈 값. m2는 원점 기준 제곱평균이며 일반적으로 분산과 다름. Tr(A²)=sum_ij aij²에서 비대각 위치도 두 번 세어 총 n²개. 각 E[aij²]=1은 실제 값1과 다름. 기댓값 선형성에는 전체 원소의 독립성이 필요하지 않음. E[m2(A)]=n, W=A/sqrt(n)이면 E[m2(W)]=1. 표본 모멘트를 정확히1로 대체하지 않음.\n',encoding='utf-8')
  start=end
 for filename,obj in [('timing.json',dict(duration=91,source='user sentence end times',lines=timing)),('manifest.json',manifest)]:
  (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(LINES)+'\n',encoding='utf-8')
 (R/'master_script.md').write_text('# 4장. 대각합과 모멘트\n\n사용자 확정 13문장·91초.\n\n'+'\n\n'.join(f'## {x["start"]}–{x["end"]}초\n\n{x["text"]}' for x in timing),encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(x["start"])} --> {stamp(x["end"])}\n{x["text"]}' for i,x in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch04\ntitle: "대각합과 모멘트"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 print('Prepared 13 shots / 91 seconds; trace identities and expectations checked.',flush=True)
if __name__=='__main__':main()
