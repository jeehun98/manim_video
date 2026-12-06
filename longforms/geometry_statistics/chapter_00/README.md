# 기하학으로 바라보는 통계학 — Chapter 0

사용자 확정 8문장·51초. 16:9 1920×1080, 30fps. 전체 문장 자막 포함. 음원 미제공으로 무음.

- 실행: `py -3.12 longforms/geometry_statistics/chapter_00/build.py`
- 대표 씬 검수: `py -3.12 longforms/geometry_statistics/chapter_00/build.py --preview --scenes 04,05,06,08`
- 결과: `exports/geometry_statistics_00_long.mp4`, 같은 이름의 `.srt`.
- 검증: `verification.json`에 소스 해시·시간·프레임·자막 영역·수학적 검사·전체 디코드 기록.

공통 절대시각 상태 함수가 여덟 독립 렌더 구간의 경계를 연결한다. 3차원 좌표를 정규직교 카메라 기저로 투영하므로 평면의 정면에서 각도가 정확하다. 평면 법선 방향의 정렬은 좌표축 압축이 아니다. 실제 중심화 결과와 상관계수를 사용한다. 회귀직선은 최소제곱 기울기, PCA 축은 중심화 산점도 공분산행렬의 실제 고유벡터다. 마지막 산점도는 다수 관측값으로 확장한 별도 예시다.

확정 원고는 master_script.md·tts_script.txt, 장면별 주장은 scenes/*/spec.md, 재현 코드는 scene.py·build.py에 있다. 평균·분산·산점도 표현 전환에는 짧은 디졸브를 사용한다. 후속 장과 음성은 포함하지 않는다.
