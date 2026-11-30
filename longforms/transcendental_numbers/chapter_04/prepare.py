"""Approved Chapter 4 narration and exact 170-second production contract."""
import json,textwrap
from pathlib import Path
R=Path(__file__).resolve().parent
SCRIPT='''6|앞서 우리는 유리수 근사의 한계를 위반하도록 새로운 수를 구성하고, 그 수가 초월수라는 사실을 증명했습니다.
12|이번에는 수의 근사 정확도가 아닌, 수학적 함수가 갖는 성질을 이용하여 초월성을 증명해 보겠습니다.
16|자연상수를 밑으로 하는 지수함수를 생각해 보겠습니다.
22|이 함수에 일을 대입하면 자연상수를 얻을 수 있고, 이를 대입하면 자연상수의 제곱을 얻을 수 있습니다.
27|그런데 이 지수함수에는 대수적 수와 관련된 특별한 성질이 존재합니다.
32|영이 아닌 대수적 수를 지수함수에 대입하면, 그 결과는 반드시 초월수가 됩니다.
34|이를 에르미트 린데만 정리라고 합니다.
42|이 정리에 따르면 자연상수뿐만 아니라, 자연상수의 제곱이나 루트 이를 지수로 갖는 값 역시 초월수라는 사실을 알 수 있습니다.
46|그리고 이러한 성질은 실수뿐만 아니라 복소수의 범위에서도 성립합니다.
50|이제 복소지수함수가 갖는 기하학적 의미를 살펴보겠습니다.
61|오일러 공식에 따르면 허수 단위와 각도를 곱한 값을 지수함수에 대입하는 것은, 복소평면 위에서 해당 각도만큼 회전한 단위원 위의 점을 나타내는 것과 같습니다.
69|각도가 영일 때는 일이라는 위치에서 시작하고, 각도가 파이에 도달하면 반 바퀴를 회전하여 마이너스 일이라는 위치에 도달합니다.
73|따라서 자연상수의 아이 파이 제곱은 마이너스 일이라는 관계를 얻을 수 있습니다.
76|이제 원주율이 대수적 수라고 가정해 보겠습니다.
80|허수 단위 아이 역시 제곱하면 마이너스 일이 되는 대수적 수입니다.
88|그리고 두 대수적 수의 곱은 항상 대수적 수이므로, 아이와 원주율을 곱한 값 역시 대수적 수가 되어야 합니다.
94|그렇다면 에르미트 린데만 정리에 의해 이 값을 지수함수에 대입한 결과는 초월수여야 합니다.
99|하지만 오일러 공식에 따르면 그 결과는 마이너스 일이라는 대수적 수입니다.
103|동일한 수가 대수적 수이면서 동시에 초월수여야 한다는 모순이 발생합니다.
108|따라서 처음의 가정과 달리 원주율은 대수적 수일 수 없으며, 초월수에 해당합니다.
114|그리고 이러한 원주율의 성질은 오랫동안 이어져 온 기하학적 문제를 해결하는 데에도 활용되었습니다.
121|반지름이 일인 원과 정확히 동일한 넓이를 갖는 정사각형을 눈금 없는 자와 컴퍼스만으로 작도할 수 있을까요?
126|원의 넓이는 파이이므로, 정사각형의 한 변의 길이는 루트 파이가 되어야 합니다.
136|그런데 자와 컴퍼스로 작도할 수 있는 길이는 주어진 단위 길이로부터 사칙연산과 제곱근 연산을 반복하여 얻을 수 있는 대수적 수에 속합니다.
142|하지만 루트 파이가 대수적 수라면, 이를 제곱한 원주율 역시 대수적 수가 되어야 합니다.
148|따라서 루트 파이 역시 초월수이며, 이러한 길이를 자와 컴퍼스만으로 정확하게 작도하는 것은 불가능합니다.
157|이처럼 수가 어떠한 대수적 관계도 만족하지 않는다는 사실은, 특정한 기하학적 연산을 통해 그 수를 만들어 낼 수 없다는 사실로도 이어집니다.
164|그렇다면 반대로 이러한 초월수를 기존의 수 체계에 추가하고 연산을 수행하면, 어떠한 새로운 수학적 구조가 만들어질까요?
170|마지막으로 대수적 수와 초월수가 각각 만들어 내는 연산 공간의 차이를 살펴보겠습니다.'''
CAPTIONS={12:'자연상수 e를 밑으로 하는 지수함수를 생각해 보겠습니다.',16:'이 함수에 1을 대입하면 e를 얻을 수 있고, 2를 대입하면 e²을 얻을 수 있습니다.',27:'0이 아닌 대수적 수를 지수함수에 대입하면, 그 결과는 반드시 초월수가 됩니다.',32:'이를 Hermite–Lindemann 정리라고 합니다.',34:'이 정리에 따르면 e뿐만 아니라, e²이나 e^√2 역시 초월수라는 사실을 알 수 있습니다.',50:'Euler 공식에 따르면 허수 단위 i와 각도 θ를 곱한 값을 지수함수에 대입하는 것은, 복소평면 위에서 해당 각도만큼 회전한 단위원 위의 점을 나타내는 것과 같습니다.',61:'각도가 0일 때는 1이라는 위치에서 시작하고, 각도가 π에 도달하면 반 바퀴를 회전하여 −1이라는 위치에 도달합니다.',69:'따라서 e^(iπ)=−1이라는 관계를 얻을 수 있습니다.',73:'이제 π가 대수적 수라고 가정해 보겠습니다.',76:'허수 단위 i 역시 제곱하면 −1이 되는 대수적 수입니다.',80:'그리고 두 대수적 수의 곱은 항상 대수적 수이므로, iπ 역시 대수적 수가 되어야 합니다.',88:'그렇다면 Hermite–Lindemann 정리에 의해 이 값을 지수함수에 대입한 결과는 초월수여야 합니다.',94:'하지만 Euler 공식에 따르면 그 결과는 −1이라는 대수적 수입니다.',103:'따라서 처음의 가정과 달리 π는 대수적 수일 수 없으며, 초월수에 해당합니다.',114:'반지름이 1인 원과 정확히 동일한 넓이를 갖는 정사각형을 눈금 없는 자와 컴퍼스만으로 작도할 수 있을까요?',121:'원의 넓이는 π이므로, 정사각형의 한 변의 길이는 √π가 되어야 합니다.',136:'하지만 √π가 대수적 수라면, 이를 제곱한 π 역시 대수적 수가 되어야 합니다.',142:'따라서 √π 역시 초월수이며, 이러한 길이를 자와 컴퍼스만으로 정확하게 작도하는 것은 불가능합니다.'}
SCENES=[(0,12,'근사에서 함수의 성질로'),(12,27,'지수함수의 입력과 출력'),(27,46,'Hermite–Lindemann 정리'),(46,73,'복소지수함수와 회전'),(73,108,'원주율의 초월성 증명'),(108,126,'원과 같은 넓이의 정사각형'),(126,136,'자와 컴퍼스의 연산 구조'),(136,157,'대수적 구조와 정확한 작도의 한계'),(157,170,'새로운 수를 더하면 무엇이 달라질까?')]
CONDITIONS='Hermite–Lindemann: α∈Q̄, α≠0이면 exp(α)∉Q̄. 복소수에도 성립하며 정리 자체의 증명은 생략하고 알려진 정리로 사용한다. exp(0)=1은 예외. Euler 공식의 θ는 실수·라디안. π∈Q̄는 임시 가정이며 iπ≠0 조건 필요. Q̄는 곱셈에 닫힘, −1은 x+1의 근. 이 정리와 Euler 항등식으로 π의 초월성을 증명한다. 주어진 단위 길이에서 눈금 없는 자와 컴퍼스를 유한 번 사용한 정확한 작도만 다룬다. 작도 가능 실수는 사칙연산·실수 제곱근으로 얻어지는 수로 모두 대수적이지만 역은 거짓. 원의 반지름1과 정사각형 한 변√π는 동일한 축척으로 그린다. √π가 대수적이면 제곱한 π도 대수적이라는 모순. 같은 넓이의 정사각형은 존재하며 정확 작도가 불가능한 것. 근사 작도와 정확 작도 구분. Q(π)의 모든 원소가 π 거듭제곱의 유한 선형결합이라는 주장은 하지 않는다.'
def main():
 lines=[];start=0
 for row in SCRIPT.splitlines():
  end,spoken=row.split('|',1);end=int(end);lines.append(dict(start=start,end=end,text=CAPTIONS.get(start,spoken),spoken_text=spoken));start=end
 scenes=[dict(id=i,start=a,end=b,title=title) for i,(a,b,title) in enumerate(SCENES,1)]
 (R/'timing.json').write_text(json.dumps(dict(duration=170,scenes=scenes,lines=lines),ensure_ascii=False,indent=2),encoding='utf-8')
 (R/'narration.md').write_text('# Chapter 4 · 원주율은 왜 초월수일까?\n\n사용자 확정 29문장·170초. 다섯 번째 제작 구간(도입을 포함한 챕터 번호 기준). 화면용 수식·영문 표기이며 발음 원문은 tts_script.txt와 spoken_text에 보존한다.\n\n'+'\n\n'.join(f"{r['start']}–{r['end']}초 · {r['text']}" for r in lines),encoding='utf-8')
 (R/'tts_script.txt').write_text('\n\n'.join(r['spoken_text'] for r in lines)+'\n',encoding='utf-8')
 def stamp(s):return f'{s//3600:02d}:{s//60%60:02d}:{s%60:02d},000'
 (R/'captions.srt').write_text('\n\n'.join(f"{i}\n{stamp(r['start'])} --> {stamp(r['end'])}\n"+'\n'.join(textwrap.wrap(r['text'],width=56,break_long_words=False,break_on_hyphens=False)) for i,r in enumerate(lines,1))+'\n',encoding='utf-8')
 for s in scenes:
  d=R/'scenes'/f"{s['id']:02d}";d.mkdir(parents=True,exist_ok=True);txt='\n\n'.join(r['spoken_text'] for r in lines if s['start']<=r['start']<s['end'])
  (d/'script.txt').write_text(txt+'\n',encoding='utf-8')
  (d/'scene.py').write_text(f'import sys\nfrom pathlib import Path\nsys.path.insert(0,str(Path(__file__).resolve().parents[2]))\nfrom visuals import Film\nclass Transcendental{s["id"]:02d}(Film):\n    index={s["id"]}\n',encoding='utf-8')
  (d/'spec.md').write_text(f"# {s['id']:02d} · {s['title']}\n\n## 목적·핵심 주장\n{s['title']}를 한 개의 독립 교체 가능한 장면으로 전달한다.\n\n## 앞 장면·시작 상태\n근사 오차 → 지수함수 → 복소지수의 회전 → 임시 가정의 두 결론 → 작도 가능한 길이 → 수 체계 확장으로 객체를 이어받는다.\n\n## 확정 TTS·길이\n{txt}\n\n사용자 확정 {s['start']}–{s['end']}초, {s['end']-s['start']}초. 음원 미제공.\n\n## 화면·애니메이션·문구\nvisuals.py의 shots({s['id']})가 절대 초 단위 이벤트와 수식·문구를 정의한다. 단위원 회전은 ValueTracker의 각도를 실제 삼각함수 좌표에 연결하여 원 위로 이동한다. 본문 y≥−2.65, 자막 중심 −3.46.\n\n## 종료·다음 연결\n같은 π·지수함수·원·수식 슬롯의 의미를 바꾸어 다음 주장으로 넘긴다. 끝은 Q(√2), Q(π)의 거듭제곱 슬롯을 나란히 배치한다. 후속 영상·음원은 미제작.\n\n## 수학적 조건\n{CONDITIONS}\n",encoding='utf-8')
 (R/'scenes.yaml').write_text('id: transcendental_numbers_chapter_04\nvideo: {width: 1920, height: 1080, fps: 30}\nscenes:\n'+''.join(f"  - id: '{s['id']:02d}'\n    directory: scenes/{s['id']:02d}\n    class: Transcendental{s['id']:02d}\n    duration_seconds: {s['end']-s['start']}\n" for s in scenes),encoding='utf-8')
 print(f'{len(lines)} sentences, {len(scenes)} scenes, {start} seconds')
if __name__=='__main__':main()
