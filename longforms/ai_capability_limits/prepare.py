from pathlib import Path
import re,json
D=Path(__file__).resolve().parent
R=D.parents[1]; E=R/'exports'; M=R/'media/ai_capability_limits';M.mkdir(parents=True,exist_ok=True)
audio=E/'인공지능_인식.mp3'
def ms(t):
 h,m,s,u=map(int,re.split('[:,]',t));return ((h*60+m)*60+s)*1000+u
chap=[1,9,22,38,55,74,91,105]
names='능력의 발견|성능의 예측|평가 기준|학습된 계산 구조|정보를 읽는 방법|해결과 설명|인식의 경계|관측하는 인간'.split('|')
plan="""1 pen 글씨를 가려도 읽을 수 있을까?|손과 펜의 움직임 / 필기 소리 / 문자 후보
3 pen 정답이 알려 주지 않는 것|추론 과정 / 정확도 / 적용 범위
5 net 새로운 질문이 드러낸 능력|같은 가중치 / 새로운 과제 / 관측된 결과
8 eye 인간은 인공지능의 능력을 어디까지 인식할 수 있을까?|발견 / 측정 / 이해
9 gpu GPU의 성능을 결정하는 두 조건|연산 처리량 / 메모리 대역폭
11 roof 성능은 어디에서 제한될까?|Roofline model
12 net 연산을 알면 기능도 알 수 있을까?|입력 / 행렬 곱과 활성화 / 출력
16 pen 손의 움직임에서 글자까지|관측된 움직임 / 학습된 관계 / 문자 후보
18 flow 설계와 학습의 차이|과제 정의 / 알고리즘 설계 / 실행
19 net 학습된 기능은 어떻게 찾을까?|학습 / 내부 구조 / 기능 검증
21 flow 무엇을 기준으로 비교할까?|같은 문제 / 모델의 답 / 공통 기준
24 chars 글자마다 점수를 준다면|문자 정확도
27 chars 한 글자라도 틀리면?|완전 일치
29 graph 같은 예측을 두 가지로 채점하면|문자별 정확도 / 문자열 전체 일치
31 graph 처음 정답이 관측되는 순간|표본 수의 영향
33 graph 점수의 변화와 능력의 변화|Schaeffer et al.  ·  NeurIPS 2023
35 flow 점수는 조건에 따라 달라진다|입력 형식 / 사용 도구 / 채점 기준
37 routes 같은 정답에 이르는 여러 경로|입력 / 계산 경로 / 출력
40 clock 나머지를 예측하는 신경망|Grokking
42 clock 원 위에서 더하는 두 수|설명용 예시  ·  mod 12
45 wave 회전의 합성과 삼각함수|Nanda et al.  ·  2023
48 board 다음 수를 예측하는 오델로 모델|수순 / 다음 수
50 board 내부에서 읽어 낸 게임판|Li et al.  ·  2023
52 flow 정답률 너머의 두 가지 발견|계산 알고리즘 / 내부 표현 / 행동
55 vector 벡터에 담긴 정보를 읽으려면|내부 표현 / 관측 방법 / 정보
57 xor 대각선끼리 같은 두 종류의 점|네 점의 좌표
59 xor 직선 하나로 나눌 수 있을까?|선형 분류
62 xor 두 좌표를 곱하면 보이는 규칙|비선형 분류
66 vector 선형 검사로 읽히지 않는 정보|내부 표현 / 선형 검사 / 미검출
68 vector 읽을 수 있는 정보는 실제로 쓰일까?|표현에 개입 / 다시 계산 / 출력 비교
70 proj 투영 방향이 바꾸는 정보|투영 전 / 투영 후
72 proj 읽지 못했다는 사실의 의미|관측 방향과 정보의 관계
74 bike 균형을 잡으려면 방정식을 알아야 할까?|자세 조절 / 균형 유지
77 flow 수행하는 능력과 설명하는 능력|문제 / 행동 / 설명
79 net 내부의 계산에서 외부의 표현으로|다차원 벡터 / 변환 / 언어와 수식
81 flow 인간도 해석 과정에 참여한다|내부 표현 / 외부 출력 / 인간의 해석
84 flow 실패는 어느 단계에서 일어났을까?|문제 해결 / 표현 / 해석과 평가
88 routes 생성된 설명과 실제 계산|문제 / 내부 계산 / 답변
91 pen 같은 필기, 여러 가지 가설|관절의 움직임 / 펜의 궤적 / 문맥
93 net 아직 이름 붙이지 못한 관계|관측 / 미지의 관계 / 반복 검증
95 proj 새로운 관측 도구가 필요한 이유|기존 관점 / 새로운 관점
97 scope 우리가 알고 있는 범위|실험한 문제 / 미검증 문제 / 아직 정의하지 못한 문제
101 scope 실험과 질문은 경계를 어떻게 바꿀까?|실험한 문제 / 미검증 문제 / 아직 정의하지 못한 문제
105 paper 질문을 반대로 읽어 보면|내가 했던 가장 바보 같은 질문은?
107 flow 질문에는 누구의 지식이 담겨 있을까?|질문자 / 질문과 답변 / 인공지능
109 paper 시험지에 담긴 두 사람의 지식|출제자 / 응시자
113 paper 무엇을 정답으로 인정할 것인가?|평가 기준 / 답변
115 eye 우리가 심연을 오랫동안 들여다보면,|그 심연 또한 우리를 들여다본다.
117 eye 인공지능을 관측하는 인간|질문 / 기준 / 해석
119 eye 우리는 누구의 한계를 보고 있을까?|인간의 지식 / 인식의 경계"""
shots={}
for row in plan.splitlines():
 n,k,v=row.split(' ',2); shots[int(n)]=(k,*v.split('|'))
subs=[]; cues=[]
for block in re.split(r'\n\s*\n',(E/'인공지능_인식.srt').read_text(encoding='utf-8-sig').strip()):
 n,t,*lines=block.splitlines();a,b=map(ms,t.split(' --> '));i=int(n);raw=' '.join(lines);s=raw
 for x,y in [('육점삼','6.3'),('일 초','1초'),('루프라인','Roofline'),('열 개','10개'),('팔십 퍼센트','80%'),('영 점 팔의 십제곱','0.8의 10제곱'),('십일 퍼센트','11%'),('그로킹','Grokking'),('십이로','12로'),('구와 오','9와 5'),('십사이므로','14이므로'),('나머지는 이가','나머지는 2가'),('일 또는 마이너스 일','1 또는 −1'),('선악의 저편','『선악의 저편』')]:s=s.replace(x,y)
 assert b>a and (not cues or 0<=a-cues[-1]['b']<=2),(i,a,cues[-1]['b'])
 cues.append(dict(i=i,a=a,b=b,s=s,raw=raw,c=sum(i>=j for j in chap)-1))
 subs.append(f'{n}\n{t}\n{s}')
def save(p,s):p.write_text(s,encoding='utf8')
if __name__=='__main__':
 save(D/'captions.srt','\n\n'.join(subs)+'\n')
 save(D/'narration.md','# 인간은 인공지능의 능력을 어디까지 인식할 수 있을까?\n\n'+'\n\n'.join((('## '+names[x['c']]+'\n\n') if x['i'] in chap else '')+x['s'] for x in cues))
 specs=[]
 for n,(k,title,label) in shots.items():
  group=cues[n-1:min([v for v in shots if v>n]+[121])-1];a=group[0]['a'];b=group[-1]['b']
  folder=D/'scenes'/f'{n:03}';folder.mkdir(exist_ok=True);raw='\n\n'.join(x['raw'] for x in group)
  save(folder/'script.txt',raw)
  t=list(shots);j=t.index(n)
  save(folder/'spec.md',f"# {title}\n\n{a}–{b} ms · {(b-a)/1000:.3f}초 · {k}\n\n앞 장면: {shots[t[j-1]][1] if j else '시작'}\n\n화면: {label}. 첫 단서부터 순차 강조 후 마지막 상태 유지.\n\n"+'\n\n'.join(f"{x['a']-a} ms — {x['raw']}" for x in group)+f"\n\n연결: {shots[t[j+1]][1] if j+1<len(t) else '종료'}\n\n도식은 개념 예시. 연구 출처와 조건은 프로젝트 README 참조.")
  specs.append(dict(id=n,start_ms=a,end_ms=b,title=title,visual=k))
 save(D/'scenes.yaml',json.dumps(dict(size=[1920,1080],fps=30,shots=specs),ensure_ascii=False,indent=2))
 print(len(cues),len(specs),cues[-1]['b'])

