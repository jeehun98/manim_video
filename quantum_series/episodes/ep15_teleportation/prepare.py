from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[3]
srt=Path('captions.srt').read_text(encoding='utf-8-sig')
def sec(s):
 h,m,s=s.replace(',','.').split(':');return 3600*int(h)+60*int(m)+float(s)
rows=[[sec(a),sec(b),s.strip()] for a,b,s in re.findall(r'([\d:,]+) --> ([\d:,]+)\n(.+)',srt)]
assert len(rows)==31 and all(0<=b[0]-a[1]<.002 for a,b in zip(rows,rows[1:]))
Path('timing.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
script='\n\n'.join(r[2] for r in rows)
Path('narration.md').write_text(script,encoding='utf8')
Path('tts_script.txt').write_text(script.replace('120도','백이십 도').replace('3분의 1','삼분의 일').replace('4분의 1','사분의 일'),encoding='utf8')
Path('brief.md').write_text("""# 값을 모르는 상태를 어떻게 전달할까?
1–5 상자에서 드러난 두 색을 스핀 표식으로 이어간다.
6–11 싱글렛의 같은 방향 반대 결과를 국소 정답표로 옮기고 중복 두 칸을 교차한다.
12–16 서로 다른 여섯 쌍에서 반대인 둘을 세어 하한과 양자 예측을 비교한다.
17–21 미지의 순수 큐비트에 이름을 붙여 한 번의 측정으로 읽을 수 없는 두 진폭을 추적한다.
22–24 새 Φ+ 쌍과 입력을 준비하고 벨 측정 결과별 수신 상태를 비교한다.
25–29 조건부 상태의 교환과 부호 보정을 보인 뒤 01 전송 예로 복원한다.
30–31 입력 소실과 고전 통신 조건을 남긴다.
원본 31구간, 문장 내 분할과 동작은 연출상 배분. 23번 뒤 1ms는 직전 자막 유지.
""",encoding='utf8')
p=root/'scripts/render.py'
s=p.read_bytes()
if b'quantum15' not in s:
 s=s.replace(b'EPISODES["quantum14"]',b'EPISODES["quantum15"] = ("quantum_series/episodes/ep15_teleportation/build.py", "Teleportation")\nEPISODES["quantum14"]').replace(b'"quantum14", "flip01"',b'"quantum14", "quantum15", "flip01"')
 p.write_bytes(s)
p=root/'README.md'
if b'ep15_teleportation' not in p.read_bytes():
 with p.open('a',encoding='utf8') as out:out.write('\n- [양자 순간이동](quantum_series/episodes/ep15_teleportation/brief.md) · `python scripts/render.py quantum15` (검토용 `--preview`) · exports/양자순간이동.mp3 결합 → exports/양자순간이동.mp4\n')
