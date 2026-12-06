"""Confirmed narration and reproducible spectra. All displayed statistics are real."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import json,shutil
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[2]
LINES=[
'5행 5열의 대칭행렬을 만들어 보겠습니다.',
'대각선과 그 위쪽에 위치한 원소들을 평균이 0이고 분산이 1인 정규분포에서 각각 독립적으로 선택하고, 아래쪽에는 대칭되는 위치의 값을 그대로 배치하겠습니다.',
'이렇게 만들어진 행렬의 고유값들을 수직선 위에 나타내고, 행렬의 크기를 10에서 50으로, 그리고 100으로 증가시켜 보겠습니다.',
'행렬의 크기가 증가하면 고유값들이 분포하는 범위도 넓어지는 경향이 나타납니다.',
'서로 다른 크기의 행렬을 동일한 기준으로 비교하기 위해 모든 원소를 행렬의 차원인 n의 제곱근으로 나누겠습니다. 이는 모든 고유값을 루트 n으로 나누는 것과 같습니다.',
'정규화된 고유값들을 일정한 구간으로 나누어 히스토그램을 만들고, 전체 막대의 면적이 1이 되도록 조정해 보겠습니다.',
'행렬의 크기를 100에서 500으로, 그리고 1000으로 증가시키면 고유값의 대부분이 마이너스 2에서 2 사이에 집중되며 분포는 반원 모양에 가까워집니다.',
'같은 크기의 행렬을 새로운 난수로 다시 만들어 보겠습니다.',
'개별 고유값은 달라지지만 전체적인 분포는 여전히비슷한 형태를 유지합니다.'.replace('여전히비슷한','여전히 비슷한'),
'이러한 극한 분포의 밀도함수는 마이너스 2에서 2 사이에서, 4에서 x의 제곱을 뺀 값의 제곱근에 2파이 분의 1을 곱한 형태로 표현됩니다.',
'이처럼 일정한 조건을 만족하는 무작위 대칭행렬의 고유값 분포가 행렬의 크기가 증가할수록 반원 분포로 수렴한다는 정리를 위그너 반원 법칙이라고 합니다.',
'정규분포에서 선택한 숫자들을 행렬로 결합했을 뿐인데, 왜 전혀 다른 형태의 확률분포가 나타나는 것일까요?']
ENDS=[2,13,21,26,37,44,53,56,62,71,80,87]
NAMES=['빈 5×5 행렬','독립 추출과 대칭 복사','크기와 고유값','고유값 범위 비교','sqrt(n) 정규화','점에서 밀도 히스토그램으로','크기 증가와 반원 발견','같은 크기의 새 표본','개별 변동과 전체 형태','극한 밀도함수','위그너 반원 법칙','입력 분포와 고유값 분포']
PLANS=[
'0–2초 빈 5×5 셀과 주대각선.',
'2–5초 표준정규 밀도와 평균0·분산1, 5–9초 상삼각 15개 독립 추출, 9–13초 하삼각 복사와 같은 두 값 강조.',
'13–21초 n=5/10/50/100의 행렬과 실제 고유값을 같은 실수축 눈금으로 나란히 배치.',
'21–26초 각 표본의 실제 최소·최대 고유값과 구간 강조.',
'26–31초 W=A/sqrt(n)와 실제 원소 변환, 31–35초 고정 눈금에서 고유값 압축, 35–37초 비교 눈금을 확대. 값 변환과 카메라 확대를 동시 진행하지 않음.',
'37–39초 n=100의 정규화 고유값, 39–41초 고정 bin에 점 쌓기, 41–44초 밀도 막대·전체 면적1.',
'44–49초 n=100→500→1000 실제 히스토그램 비교, 49–53초 [-2,2] 강조. 이론 곡선은 아직 표시하지 않음.',
'53–56초 새로운 독립 n=1000 표본과 실제 히스토그램으로 변경.',
'56–60초 추가 표본 두 개 비교, 60–62초 실제 중앙 고유값 확대 삽입으로 국소 변동과 전체 안정성 대비.',
'62–65초 처음으로 황금색 이론 곡선, 65–69초 밀도 수식, 69–71초 지지집합과 면적1.',
'71–76초 서로 다른 n의 실제 막대를 동일 이론 곡선과 비교, 76–80초 법칙 이름과 수렴 표기·조건.',
'80–84초 정규밀도→행렬→반원밀도, 84–87초 중앙 행렬로 카메라 이동. 별도 엔드카드와 다음 편 예고 없음.']
def main():
 rng=np.random.default_rng(42);data={};summary={}
 def sym(n):
  u=np.triu(rng.standard_normal((n,n)));return u+np.triu(u,1).T
 for n in [5,10,50,100,500,1000]:
  a=sym(n);v=np.linalg.eigvalsh(a);data[f'm{n}']=a;data[f'e{n}']=v;data[f'w{n}']=v/np.sqrt(n)
  summary[str(n)]=dict(raw=[float(v[0]),float(v[-1])],normalized=[float(v[0]/np.sqrt(n)),float(v[-1]/np.sqrt(n))])
 for j in range(3):
  a=sym(1000);data[f'trial{j}']=a;data[f'tspec{j}']=np.linalg.eigvalsh(a)/np.sqrt(1000)
 # Fixed bins of width .2 cover all samples, not just the limiting support.
 bins=np.linspace(-2.6,2.6,27);data['bins']=bins
 for key in ['w100','w500','w1000','tspec0','tspec1','tspec2']:
  vals=data[key];count,_=np.histogram(vals,bins=bins);assert count.sum()==len(vals)
  density=count/(len(vals)*np.diff(bins));assert abs(float(np.sum(density*np.diff(bins)))-1)<1e-12
  data[f'count_{key}']=count;data[f'density_{key}']=density
 np.savez_compressed(R/'experiments.npz',**data)
 assert all(np.allclose(data[f'm{n}'],data[f'm{n}'].T) for n in [5,10,50,100,500,1000])
 assert max(abs(data['e100']))<22
 assert np.allclose(np.linalg.eigvalsh(data['m5']/np.sqrt(5)),data['w5'])
 (R/'numerical_verification.json').write_text(json.dumps(dict(seed=42,bin_width=.2,histogram_area=1,bin_limits=[-2.6,2.6],normalization_verified=True,ranges=summary),indent=2),encoding='utf-8')
 start=0;timing=[];manifest=[]
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';shutil.copytree(ROOT/'longforms/_template/scenes/01_example',sd,dirs_exist_ok=True)
  timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d} {name}\n\n## 목적과 주장\n{name}를 관찰한다.\n\n## 앞 장면과 연결\n행렬·고유값 축·경험적 분포를 유지하며 카메라 관찰 범위를 변경한다.\n\n## 확정 내레이션\n{text}\n\n사용자 확정 {start}–{end}초, {end-start}초. 음원 미제공.\n\n## 화면·애니메이션\n{plan}\n\n## 화면 텍스트\nvisuals.py 해당 shot 메서드의 수식·라벨. 원문 자막은 별도 하단 영역.\n\n## 시작·종료 상태\n빈 행렬에서 출발해 실제 계산 결과를 따라가고, 마지막은 원인을 탐구할 행렬 내부를 관찰.\n\n## 정확성\n상삼각과 대각 독립 N(0,1), 아래쪽은 동일 변수 복사. 실제 eigvalsh 사용. 정규화 전후 동일 표본. 고정 bin 너비0.2와 밀도 높이 N_j/(n*dx), 전체 면적1. 표시 밖 표본 없음 확인. n=1000 히트맵은 일부 원소. 62초 이전 이론 곡선 없음. 유한 표본 변동은 유지하며 반원은 극한 분포로 구분.\n',encoding='utf-8')
  start=end
 for filename,obj in [('timing.json',dict(duration=87,source='user sentence end times',lines=timing)),('manifest.json',manifest)]:
  (R/filename).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(LINES)+'\n',encoding='utf-8')
 (R/'master_script.md').write_text('# 3장. 위그너 반원 법칙\n\n사용자 확정 12문장·87초.\n\n'+'\n\n'.join(f'## {x["start"]}–{x["end"]}초\n\n{x["text"]}' for x in timing),encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(x["start"])} --> {stamp(x["end"])}\n{x["text"]}' for i,x in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch03\ntitle: "위그너 반원 법칙"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 print('Prepared 12 shots / 87 seconds; exact spectra and density areas verified.',flush=True)
if __name__=='__main__':main()
