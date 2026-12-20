from pathlib import Path
import re,json
src=Path('../../exports/순수_혼합.srt').read_text(encoding='utf-8-sig')
def sec(s):
 h,m,x=re.split(':',s);return int(h)*3600+int(m)*60+float(x.replace(',','.'))
subs=[[sec(a),sec(b),c.strip()] for a,b,c in re.findall(r'([\d:,]+) --> ([\d:,]+)\n([^\n]+)',src)]
assert len(subs)==128 and all(a<b and (not i or 0<=a-subs[i-1][1]<.0011) for i,(a,b,c) in enumerate(subs))
plans={1:'두 장치의 Z축 통계 비교',7:'동전과 중첩의 준비 과정',11:'측정축 회전과 확률의 변화',18:'정사영에서 내적으로',23:'괄호 이동과 외적의 네 성분',30:'두 경로에서 밀도행렬 가중평균으로',37:'대각 성분과 교차항 비교',42:'네 항을 합산한 X축 확률',47:'자기 정사영과 반례',55:'상태벡터와 기저 의존성',60:'행렬 제곱과 멱등성',65:'대각합과 순도',70:'준비 확률에 따른 포물선',76:'측정 평균을 세 좌표로',81:'세 좌표에서 행렬 복원',85:'순도와 거리의 제곱',92:'벡터 길이와 동심구',99:'지름에서 포물선으로',106:'교차항의 상쇄와 볼록결합',112:'고정점을 지나는 현의 회전',120:'두 장치의 투영과 실제 길이'}
cuts=[subs[i-1][0] for i in plans]+[subs[-1][1]]
for j,(i,title) in enumerate(plans.items()):
 d=Path('scenes')/f'{j:02}';d.mkdir(parents=True,exist_ok=True)
 d.joinpath('spec.md').write_text(f'# {title}\n\n{cuts[j]:.3f}–{cuts[j+1]:.3f}초 · 1920×1080 30fps · film.py {j}\n\n'+'\n\n'.join(f'{a:.3f}–{b:.3f}  {c}' for a,b,c in subs if cuts[j]<=a<cuts[j+1]),encoding='utf8')
Path('timing.json').write_text(json.dumps(dict(cuts=cuts,subs=subs,names=list(plans.values())),ensure_ascii=False,indent=1),encoding='utf8')

visuals="""Z축 두 측정기와 확률 막대가 같은 분포를 가리킨다.
동전의 양면과 고정된 플러스 상태를 분리해 보인다.
측정축이 X축까지 회전하면 두 번째 막대만 플러스에 모인다.
플러스 벡터의 투영과 확률 막대를 연동한다.
외적의 행과 열을 네 칸에 대응시키고 대각과 교차항을 구분한다.
두 조건부 경로의 측정 벡터를 묶고 준비 확률로 평균한다.
두 사영행렬의 평균과 플러스 행렬의 교차항을 대조한다.
네 칸을 차례로 강조하고 절반씩 곱한 합을 확률로 읽는다.
단위벡터와 절반으로 줄어든 벡터를 회전시키며 내적을 비교한다.
기저를 바꾸며 순수 상태의 교차항도 0이 됨을 보인다.
가운데 내적이 1로 수축해 바깥 두 벡터가 남는다.
원행렬과 제곱의 대각합을 구분하고 두 순도를 대조한다.
직교 상태의 혼합비와 대각행렬 및 포물선 위의 점을 연동한다.
독립적으로 준비한 X Y Z 표본의 평균을 좌표로 사용한다.
확률의 합과 차이에서 대각을, X Y 평균에서 교차항을 복원한다.
대각 제곱과 켤레의 곱에서 거리 제곱을 얻는다.
XZ 단면에서 축에 내린 투영과 반지름 및 순도를 구분한다.
남북극을 잇는 지름의 높이와 포물선의 가로축을 연결한다.
X축 양 끝의 교차항을 상쇄하고 혼합비를 움직인다.
고정점을 지나는 현을 돌리고 두 교점의 가중치를 갱신한다.
중심과 X축 끝의 점을 같은 축에 투영해 길이와 그림자를 비교한다.""".splitlines()
index=[]
for j,(i,name) in enumerate(plans.items()):
 d=Path('scenes')/f'{j:02}';duration=round(cuts[j+1]-cuts[j],3)
 index.append(dict(id=j,title=name,duration_seconds=duration))
 with (d/'spec.md').open('a',encoding='utf8') as out:
  out.write(f'\n## 연출 · {duration}초\n\n{visuals[j]}\n\n시작 기준은 {visuals[j-1] if j else "두 독립 장치의 준비"}\n\n연결 대상은 {visuals[j+1] if j+1<len(visuals) else "추가 예고 없이 종료"}\n\n단일 큐비트의 이상적 사영 측정을 가정한다. 화면 제목과 자막은 위 원문을 사용하며 문장 내 동작은 film.py에서 보간한다.\n')
Path('scenes.yaml').write_text(json.dumps(dict(width=1920,height=1080,fps=30,scenes=index),ensure_ascii=False,indent=2),encoding='utf8')
