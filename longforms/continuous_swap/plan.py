from pathlib import Path
import json,re
def save(p,s):Path(p).write_text(s,encoding='utf8')
raw=Path('NARRATION_TIMELINE.txt').read_text(encoding='utf-8-sig')
ls=[s for s in raw.splitlines() if s.strip()]
texts=ls[::2]; ends=[0]+list(map(int,ls[1::2]))
save('master_script.md','\n\n'.join(texts))
plan="""교환의 조건|두 점 표시/두 점 자리 교환/중간 위치에서 경로 추적/고전과 양자 경로 대조/선분과 원호 강조/선분 확대
확률의 좌표|두 결과 표시/좌표축과 벡터 생성/합과 부호 제한/끝점 연결/선분 위 혼합비 이동/양 끝점 강조
단체의 꼭짓점|세 번째와 네 번째 꼭짓점 추가 후 회전/꼭짓점과 단체 차원 대응/변환할 꼭짓점 선택
열과 출력|선분 복귀/독립적인 두 전이 확률 이동/두 출력 열 배치/열별 색 추적/각 열의 합 계산/확률행렬 명명
연속 보간|두 전이율을 t로 통일/양 끝 행렬 비교/전 구간 보간/선분 길이 추적
정보 손실|양 끝점 접근/중점에서 합류/내부점까지 재수축/같은 출력 강조/차원 감소 표시
행렬식|대각곱 표시/제곱 전개 후 소거/양 끝 부호 표시/영점 도달/역행렬 부재 표시
모든 경로|일반 경로로 변경/끝값 고정/곡선과 영점 교차/중간값 정리 결론
확률적 역변환|출력 범위 표시/대수적 역 구분/전체 단체 조건 추가
음수 반례|사분의 일로 수축/역 존재 확인/역행렬 음수 강조/실제 출력과 전체 구간 역상 비교/두 행렬 조건 병치
극점 보존|꼭짓점에서 혼합점으로 이동/역을 두 항에 분배/원래 꼭짓점 표시/극점 조건 적용/단사성 대조/모순 표시
열의 배치|꼭짓점 대응/서로 다른 도착점 강조/열별 단위벡터 채우기/순열행렬 명명/전치 역 확인
유한한 군|선분 복귀/두 꼭짓점 강조/두 배치 나열/삼각형 여섯 배치와 일반화/군 기호 표시/고립된 배치 강조/연속 경로 불가
혼합의 필요성|전체 선분 확대/내부 혼합점 통과/순수 경로 질문
확률에서 진폭으로|두 결과 유지/진폭 좌표 도입/절댓값 제곱/실수로 제한/선분과 원의 제약 비교
직교 회전|두 화살표 함께 회전/길이와 직각 추적/직각 회전 완성/전체 부호 동일시
같은 통계와 다른 상태|45도까지 동시 진행/두 거리 대조/역회전 복원/측정축 회전/두 기준 통계 비교/유니터리 조건
블로흐 공|밀도행렬 좌표로 전환/내부와 표면 표시/고전 지름 강조/대척점 표면 회전
교환의 답|두 입력 복귀/동시 교환 재현/순열 조건 재확인/직교 회전 완성/이산과 연속 대조
하디의 공리|순수 경로 강조/다섯 공리 중 연속성 표시/조건의 한계/원리에서 공간 선택/표면 경로와 결론""".splitlines()
i=0;rows=[];cuts=[0];names=[]
for n,l in enumerate(plan):
 name,actions=l.split('|');names.append(name);p=Path(f'scenes/{n:02}');p.mkdir(exist_ok=True)
 start=i
 for action in actions.split('/'):
  rows.append(dict(start=ends[i],end=ends[i+1],text=texts[i],scene=n,action=action));i+=1
 cuts.append(ends[i]);save(p/'script.txt','\n'.join(texts[start:i]))
assert i==len(texts)
for j,r in enumerate(rows):
 r.update(inherit=rows[j-1]['action'] if j else '두 입력',next=rows[j+1]['action'] if j+1<i else '완결')
for n,name in enumerate(names):
 rr=[r for r in rows if r['scene']==n]
 save(f'scenes/{n:02}/spec.md',f'# {name} · {cuts[n]}–{cuts[n+1]} s\n\n고정 시점, 청색 0과 주황 1 유지. 첫 문장의 상황에서 마지막 문장의 관계까지 추적.\n\n'+ '\n\n'.join(f"{r['start']}–{r['end']}  {r['text']}\n\n{r['inherit']} → **{r['action']}** → {r['next']}" for r in rr))
save('timing.json',json.dumps(dict(rows=rows,cuts=cuts,names=names),ensure_ascii=False,indent=2))
save('scenes.yaml',json.dumps([dict(id=n,title=name,start=cuts[n],end=cuts[n+1]) for n,name in enumerate(names)],ensure_ascii=False,indent=2))
print(cuts)
def stamp(ms):return f'00:{ms//60000:02}:{ms//1000%60:02},{ms%1000:03}'
subs=[]
for r in rows:
 s=r['text'];a=r['start']*1000;b=r['end']*1000
 parts=[]
 while len(s)>44:
  k=min([j for j,c in enumerate(s) if c==' ' and 14<j<=43],key=lambda j:abs(j-min(35,len(s)/2))-(7 if s[j-1]==',' else 0)-(3 if s[j-1] in '고며면는서만' else 0))
  parts.append(s[:k]);s=s[k+1:]
 parts.append(s)
 for j,s in enumerate(parts):
  e=a+round((b-a)*len(s)/sum(map(len,parts[j:])))
  subs.append((a,e,s));a=e
save('subs.json',json.dumps(subs,ensure_ascii=False))
save('swap.srt',''.join(f'{j+1}\n{stamp(a)} --> {stamp(b)}\n{s}\n\n' for j,(a,b,s) in enumerate(subs)))
