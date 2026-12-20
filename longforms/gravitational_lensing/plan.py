from pathlib import Path
import json,re,shutil
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
media=ROOT/'media/gravitational_lensing'
media.mkdir(exist_ok=True,parents=True)
audio=ROOT/'exports/중력_렌즈.mp3'
def seconds(s):
 h,m,s,f=map(int,re.split('[:,]',s));return 3600*h+60*m+s+f/1000
rows=[]
for b in (ROOT/'exports/중력_렌즈.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'):
 j,ts,*words=b.splitlines()
 rows.append((int(j),*map(seconds,ts.split(' --> ')),' '.join(words)))
assert len(rows)==192 and all(i==r[0] and r[2]>r[1] for i,r in enumerate(rows,1))
assert all(0<=round((y[1]-x[2])*1000)<=1 for x,y in zip(rows,rows[1:]))
times=[0]+[r[1] for r in rows]+[rows[-1][2]]
parts=[
(1,'sky','두 상과 고리','실제 고리에서 시작해 점질량 렌즈의 입력 z와 출력 w를 두 평면에 연결한다.'),
(12,'inverse','켤레와 역수','30° 벡터를 반사하고 역수로 되돌린다. 길이 곱을 추적해 원의 고정점을 보인다.'),
(24,'line','직선의 반전','1+it의 자취를 추적해 원점이 빠진 원을 얻고 완전제곱으로 확인한다.'),
(36,'grid','격자의 반전','직선 하나를 격자로 확장하고 각 선의 대응 원을 계산한다.'),
(40,'subtract','두 위치의 차','같은 점의 반전에서 원점으로 차벡터를 옮기고 새 곡선을 그린다.'),
(47,'radial','방향이 바뀌는 경계','격자에 뺄셈을 적용한 후 r−1/r의 부호 변화를 관찰한다.'),
(55,'pair','하나의 값과 두 입력','2와 −1/2을 대입해 동일한 1.5를 얻는다.'),
(64,'symmetry','반전과 반 바퀴 회전','T로 짝지은 두 점의 동시 궤적을 한 출력에 포갠다.'),
(73,'roots','두 개의 해','공선성으로 직선 하나에 제한하고 판별식과 두 근의 곱을 확인한다.'),
(84,'circle','원점에서 사라지는 방향의 제약','광원이 0에 도착하고 두 해가 반원을 그린다.'),
(91,'preimage','원점의 역상','원 방정식을 전개하고 고정점 전체가 0에 대응하는 것을 관찰한다.'),
(103,'zoom','국소 선형화','실제 비선형 격자의 크기를 반감하면서 차분 몫을 확대한다.'),
(110,'rates','두 방향의 변화율','원호 길이 비와 반지름 증분을 분리해 두 고유값을 구한다.'),
(119,'matrix','야코비 행렬','두 열을 구성하고 단위원에서 접선 방향 성분만 소실되는 것을 보인다.'),
(127,'kernel','복원할 수 없는 정보','서로 다른 두 입력 벡터를 같은 출력으로 보낸다.'),
(134,'flip','방향 반전','고유값이 0을 가로지르는 동안 번호가 있는 꼭짓점의 순서를 추적한다.'),
(142,'critical','임계곡선과 카우스틱','특이점들을 모아 단위원과 그 상을 나란히 비교한다.'),
(146,'area','확대율의 역수 관계','동일 광원 패치의 국소 상과 행렬식으로 면적비 16을 확인한다.'),
(157,'finite','유한한 크기의 광원','중심 원반 반경과 고리 내외경으로 점광원 극한을 비교한다.'),
(160,'compose','밝기 함수의 합성','화소 하나가 광원 위치와 밝기를 찾아가는 과정을 전체로 확장한다.'),
(166,'disk','원반과 고리','반쪽을 색칠한 원반을 이동하고 실제 역표본화로 고리를 만든다.'),
(178,'galaxy','은하의 밝기 분포','허블 M74를 같은 함수에 입력해 변형하고 실제 관측과 구분한다.'),
(182,'end','같은 원을 찾는 세 조건','반전의 고정점과 원점의 역상, 특이점을 단위원에 중첩한다.')]
ends=[r[0] for r in parts[1:]]+[193]
if __name__=='__main__':
 ref=''.join((D/'tts_script.txt').read_text(encoding='utf-8-sig').split())
 print('matches',ref==''.join(''.join(r[3].split()) for r in rows))
 meta=[]
 for j,((a,name,title,claim),b) in enumerate(zip(parts,ends),1):
  path=D/'scenes'/f'{j:02}_{name}';path.mkdir(exist_ok=True)
  x,y=times[a],times[b]
  (path/'spec.md').write_text(f'# {title}\n\n{x:.3f}–{y:.3f}초 · 음성 {y-x:.3f}초 · 문장 {a}–{b-1}\n\n{claim}\n\n공통 시계와 앞뒤 좌표를 유지한다. python build.py render {j}로 교체한다.\n',encoding='utf8')
  (path/'script.txt').write_text('\n'.join(r[3] for r in rows[a-1:b-1]),encoding='utf8')
  meta.append(dict(id=j,slug=name,title=title,start=x,end=y,duration_seconds=round(y-x,3),frames=round(30*y)-round(30*x)))
 (D/'scenes.yaml').write_text(json.dumps(dict(id='gravitational_lensing',video=dict(width=1920,height=1080,fps=30),scenes=meta),ensure_ascii=False,indent=2),encoding='utf8')
 (D/'timing.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),encoding='utf8')
 shutil.copyfile(ROOT/'exports/중력_렌즈.srt',D/'captions.srt')
 print('samples',len(rows),sum(r['frames'] for r in meta))


