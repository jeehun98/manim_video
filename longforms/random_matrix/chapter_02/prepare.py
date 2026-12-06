"""Confirmed 71-second narration and actual spectra; no estimated speech timing."""
import json,shutil
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent;ROOT=R.parents[2]
LINES=[
'간단한 2행 2열의 행렬을 하나 만들고, 평면 위의 여러 벡터에 곱해 보겠습니다.',
'일반적으로 행렬이 벡터에 작용하면 벡터의 크기뿐만 아니라 방향도 변화합니다.',
'그런데 여러 방향의 벡터 중에는 행렬이 작용한 결과가 자기 자신에 어떤 수를 곱한 것과 일치하는 특별한 벡터들이 존재할 수 있습니다.',
'이러한 영벡터가 아닌 벡터를 고유벡터라고 하고, 벡터에 곱해지는 수를 고유값이라고 합니다.',
'지금 보이는 행렬은 한 방향의 벡터를 세 배로 확대하지만, 그에 수직인 방향의 벡터는 변화시키지 않습니다. 따라서 두 고유값은 3과 1입니다.',
'반면 평면을 90도 회전시키는 행렬의 경우에는 실수 범위에서 이러한 고유벡터를 발견할 수 없습니다. 이 행렬의 고유값은 복소수로 나타납니다.',
'먼저 고유값을 하나의 수직선 위에서 비교하기 위해, 모든 고유값이 실수로 나타나는 대칭행렬을 사용해 보겠습니다.',
'대칭행렬에서는 서로 수직인 고유벡터들을 기저로 선택할 수 있으므로, 행렬의 작용을 각각의 방향에 대한 확대와 축소, 그리고 방향의 반전으로 표현할 수 있습니다.',
'100행 100열의 대칭행렬이라면 중복을 포함해 100개의 실수 고유값을 얻을 수 있습니다.',
'이제 수많은 행렬 원소를 직접 비교하는 대신, 각 행렬이 만들어 내는 고유값들의 분포를 관찰해 보겠습니다.']
ENDS=[4,9,18,24,33,42,49,59,64,71]
NAMES=['행렬과 여러 방향의 벡터','크기와 방향의 변화','특별한 방향의 발견','고유벡터와 고유값','두 고유값 3과 1','90도 회전과 복소 고유값','실수 대칭행렬의 선택','고유기저와 독립적인 스칼라 곱','100차원으로 확장','행렬에서 스펙트럼으로']
PLANS=[
'0–1초 여러 방향 벡터 공간, 1–2초 A=[[2,1],[1,2]], 2–4초 단위원과 여러 동일 길이 벡터.',
'4–5초 x축 벡터 강조, 5–7초 (1,0)에서 (2,1)로 변환, 7–9초 다른 벡터와 원을 타원으로.',
'9–10초 한 벡터 추적, 10–14초 각도 0→45도와 정지, 14–17초 135도까지 탐색, 17–18초 두 직교 직선.',
'18–20초 45도 방향 확대, 20–22초 Av=lambda v, 22–24초 v!=0와 용어.',
'24–28초 첫 방향 3배, 28–30초 두 번째 방향 유지와 직각 표시, 30–33초 1과 3을 실수축으로 추출.',
'33–35초 회전행렬, 35–39초 벡터와 그 상이 항상 90도임을 추적, 39–42초 별도 복소 고유값 공간에 ±i.',
'42–45초 회전행렬에서 대칭행렬로, 45–47초 같은 비대각 원소와 전치, 47–49초 실수축에 1과 3.',
'49–52초 직교 고유기저, 52–54초 도형과 좌표축을 함께 -45도 회전, 54–59초 고유값을 3,1에서 2.5,-0.6으로 변경하며 실제 A=QDQ^T도 갱신.',
'59–61초 2×2, 61–62초 10×10, 62–64초 100×100과 실제 고유값.',
'64–68초 세 100×100 행렬의 스펙트럼, 68–71초 고유값으로 카메라 이동. 아직 반원 곡선이나 밀도 히스토그램은 표시하지 않음.']
def main():
 rng=np.random.default_rng(20261207);a=np.array([[2.,1.],[1.,2.]]);rot=np.array([[0.,-1.],[1.,0.]])
 q=np.array([[1.,-1.],[1.,1.]])/np.sqrt(2)
 data=dict(a=a,rotation=rot,q=q)
 def sym(n):
  x=rng.standard_normal((n,n));return np.triu(x)+np.triu(x,1).T
 for n in [10,100]:
  x=sym(n);data[f'm{n}']=x;data[f'e{n}']=np.linalg.eigvalsh(x)
 for i in range(3):
  x=data['m100'] if i==0 else sym(100);data[f'trial{i}']=x;data[f'spec{i}']=np.linalg.eigvalsh(x)
 np.savez_compressed(R/'experiments.npz',**data)
 timing=[];manifest=[];start=0
 for i,(text,end,name,plan) in enumerate(zip(LINES,ENDS,NAMES,PLANS),1):
  sd=R/'scenes'/f'{i:02d}';shutil.copytree(ROOT/'longforms/_template/scenes/01_example',sd,dirs_exist_ok=True)
  timing.append(dict(id=i,start=start,end=end,text=text));manifest.append(dict(id=f'{i:02d}',directory=f'scenes/{i:02d}',class_name=f'Shot{i:02d}',start=start,duration_seconds=end-start))
  (sd/'script.txt').write_text(text+'\n',encoding='utf-8')
  (sd/'scene.py').write_text(f"import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Chapter\nclass Shot{i:02d}(Chapter):\n index={i}\n",encoding='utf-8')
  (sd/'spec.md').write_text(f'# {i:02d} {name}\n\n## 목적과 주장\n{name}를 관찰한다.\n\n## 앞 장면과 연결\n행렬·원점·벡터·고유값 축을 재사용하며 관찰 공간을 이동한다.\n\n## 확정 내레이션\n{text}\n\n사용자 확정 {start}–{end}초, {end-start}초. 음원 미제공.\n\n## 화면·애니메이션\n{plan}\n\n## 화면 텍스트\nvisuals.py 해당 shot 메서드. 원문 자막은 하단에 별도 배치.\n\n## 시작·종료 상태\n이전 대상에서 카메라로 연결. 마지막은 세 행렬과 그 스펙트럼이며 다음 편이나 타이틀을 추가하지 않음.\n\n## 정확성\n실수 대칭행렬 A의 고유값 3,1. 고유벡터는 영벡터 제외. 90도 회전행렬의 고유값 ±i, 실수 비영 고유벡터 없음. 벡터 공간과 복소 고유값 공간 구분. Q의 열은 정규직교 고유벡터. 고유값 변경 시 D뿐 아니라 실제 A=QDQ^T도 변경. 고차원 행렬은 대칭성을 유지하고 실제 eigvalsh 값 사용. 스펙트럼만으로 행렬 전체를 복원한다고 주장하지 않음.\n',encoding='utf-8')
  if i==5:(sd/'scene.py').write_text((R/'scene_05.template').read_text(encoding='utf-8'),encoding='utf-8')
  start=end
 (R/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'timing.json').write_text(json.dumps(dict(duration=71,source='user sentence end times',lines=timing),ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(LINES)+'\n',encoding='utf-8')
 (R/'master_script.md').write_text('# 2장. 행렬의 구조와 고유값\n\n사용자 확정 10문장·71초.\n\n'+'\n\n'.join(f'## {x["start"]}–{x["end"]}초\n\n{x["text"]}' for x in timing),encoding='utf-8')
 def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f'{i+1}\n{stamp(x["start"])} --> {stamp(x["end"])}\n{x["text"]}' for i,x in enumerate(timing))+'\n',encoding='utf-8')
 (R/'scenes.yaml').write_text('id: random_matrix_ch02\ntitle: "행렬의 구조와 고유값"\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f'  - id: "{m["id"]}"\n    directory: {m["directory"]}\n    class: {m["class_name"]}\n    duration_seconds: {m["duration_seconds"]}\n' for m in manifest),encoding='utf-8')
 assert np.allclose(a,q@np.diag([3,1])@q.T) and np.allclose(q.T@q,np.eye(2))
 assert np.allclose(np.sort_complex(np.linalg.eigvals(rot)),np.array([-1j,1j]))
 assert all(np.allclose(data[f'trial{i}'],data[f'trial{i}'].T) for i in range(3))
 (R/'numerical_verification.json').write_text(json.dumps(dict(seed=20261207,eigenvalues_A=[1,3],rotation_eigenvalues=['i','-i'],orthogonal_basis=True,spectral_reconstruction=True,real_eigenvalues_100=[len(data[f'spec{i}']) for i in range(3)]),indent=2),encoding='utf-8')
 print('Prepared ten shots / 71 seconds; actual real spectra verified.',flush=True)
if __name__=='__main__':main()
