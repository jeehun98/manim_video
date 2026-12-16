from pathlib import Path
import json,re,os
os.chdir(Path(__file__).parent)
def sec(s):
 h,m,s=re.split(':',s.replace(',','.'));return int(h)*3600+int(m)*60+float(s)
rows=[(sec(a),sec(b),s.strip()) for a,b,s in re.findall(r'([\d:,]+) --> ([\d:,]+)\n(.+)',Path('film.srt').read_text(encoding='utf-8-sig'))]
assert len(rows)==101 and all(0<=b[0]-a[1]<.002 for a,b in zip(rows,rows[1:]))
chapters=[
(1,'31쪽의 논문','논문에서 정식 인용과 기존 지식의 흔적을 구분한다.'),
(7,'자석과 도체','상대 거리가 같은 두 운동과 유도 전류의 설명을 비교한다.'),
(12,'두 가지 원리','역학과 전자기학, 관측에서 두 원리로 연결한다.'),
(17,'인용과 전제','이미 알려진 지식과 문헌 표기의 차이를 추적한다.'),
(21,'떨어진 두 시계','기차 도착에서 빛의 왕복 중점으로 동시성을 정의한다.'),
(27,'움직이는 막대','같은 빛의 왕복을 두 계에서 추적하고 반사 시각을 비교한다.'),
(35,'갈릴레이 변환','이동 원점을 빼면 빛의 속력이 달라지는 문제를 보인다.'),
(41,'두 방향의 빛','선형 변환과 양방향 광선, 역변환으로 계수를 정한다.'),
(46,'로런츠 변환','전자기학과 시공간 원리에서 같은 식으로 이어지는 경로를 비교한다.'),
(54,'시간 지연','같은 시계의 두 사건에서 고유시간을 구한다.'),
(59,'길이와 속도','동시 측정과 위치 변화율로 변환의 결과를 얻는다.'),
(64,'하나의 변환','세 가지 조건에서 세 결과로 갈라지는 구조를 보인다.'),
(69,'전자기장의 변환','기존 방정식에 변환을 적용해 횡방향 장을 비교한다.'),
(75,'다시 자석과 도체','두 설명을 연결하고 전자기학의 응용으로 확장한다.'),
(83,'본문에 남은 이름들','서론과 6절, 9절을 짚고 제목으로 돌아간다.'),
(91,'무엇이 변하지 않는가','빛의 경로와 시간축의 변화를 비교하고 전자기학으로 돌아간다.')]
cuts=[];index=[]
for j,(a,title,desc) in enumerate(chapters):
 b=chapters[j+1][0]-1 if j+1<len(chapters) else 101
 start,end=rows[a-1][0],rows[b-1][1];cuts.append(start)
 d=Path('scenes')/f'{j+1:02}'
 if j==0 and Path('scenes/01_example').exists():Path('scenes/01_example').rename(d)
 d.mkdir(exist_ok=True)
 (d/'spec.md').write_text(f'# {title}\n\n{desc}\n\nSRT {a}–{b} / {start:.3f}–{end:.3f} s / {round(end*30)-round(start*30)} frames\n',encoding='utf8')
 (d/'script.txt').write_text('\n'.join(s for _,_,s in rows[a-1:b]),encoding='utf8')
 index.append(dict(id=j+1,title=title,start=start,end=end))
cuts.append(end)
Path('master_script.md').write_text('\n\n'.join(s for _,_,s in rows),encoding='utf8')
Path('scenes.yaml').write_text(json.dumps(index,ensure_ascii=False,indent=2),encoding='utf8')
Path('timing.json').write_text(json.dumps(dict(cuts=cuts,names=[x[1] for x in chapters],rows=rows),ensure_ascii=False,indent=2),encoding='utf8')
