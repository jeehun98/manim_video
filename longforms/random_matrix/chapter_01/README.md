# 1장 — 행렬을 확률적 대상으로 바라보기

사용자 확정 8문장·54초. 종료 시각 **5, 11, 19, 26, 33, 41, 48, 54초**를 그대로 사용한다. 16:9 1920×1080, 30fps, 전체 내레이션 자막 포함. 음원이 제공되지 않아 무음이다. 0장에 자동으로 연결하거나 미제작 2장을 추가하지 않는다.

## 실행

프로젝트 루트, Python 3.12 / Manim Community 0.21.0 / NumPy / FFmpeg·FFprobe / LaTeX / Malgun Gothic.

```powershell
python longforms/random_matrix/chapter_01/prepare.py
python longforms/random_matrix/chapter_01/build.py --preview --scene 3
python longforms/random_matrix/chapter_01/build.py
```

`--scene 1`부터 `--scene 8`까지 독립 렌더 가능. `--preview`는 대표 씬 검수용 854×480 30fps. 소스·공통 도구·수치 자료·타이밍·해상도·fps의 SHA256이 같은 경우에만 재사용한다. 최종 concat은 프레임 인덱스로 타임스탬프를 재구성해 정확히 54초·1620프레임을 만든다.

- 영상: `exports/random_matrix_ch01_54s_final.mp4`
- 별도 자막: `exports/random_matrix_ch01_54s_final.srt`
- 씬별 영상: `media/random_matrix_ch01/final/01.mp4` … `08.mp4`
- 확정 대본: `master_script.md`, `tts_script.txt`
- 시간·씬 인덱스: `timing.json`, `manifest.json`, `scenes.yaml`
- 수학 검사: `numerical_verification.json`
- 최종 자동 검사: `verification_final.json`

## 수학·연출 기준

네 원소는 독립인 공정 ±1 모형이며 대칭행렬로 제한하지 않는다. 16개 조합은 `itertools.product`로 완전 열거한다. 동전 결과와 비교할 행렬은 콘티의 대표 사례이며 임의 실험의 실제 결과라고 주장하지 않는다. 균등·정규분포의 네 원소는 seed=20261206으로 독립 추출한다. 균등분포는 U[-1,1], 정규분포는 N(0,1)이며 이 장에서는 분산을 맞춘 보편성 비교를 하지 않는다.

행렬 A0=[[1,-1],[1,1]]의 열은 (1,1), (-1,1)이다. 양의 45도 회전과 sqrt(2) 확대에 해당한다. 두 번째 대표 행렬 [[1,1],[-1,1]]은 반대 회전과 같은 확대이며 세 번째 [[1,1],[1,1]]은 상이 직선 y=x인 계수 1 변환이다. 모든 격자·벡터·정사각형은 실제 행렬곱으로 계산한다. 각 새 행렬은 초기 격자에서 시작하며 이전 행렬과 합성하지 않는다. 기준 좌표축은 변형하지 않는다.

`chapter_00/visuals.py`의 색상·폰트·수식·화살표 헬퍼를 재사용한다. 카메라는 동전→행렬 생성→가능한 행렬→분포→변환 공간을 이동한다. 자막과 헤더는 화면에 고정하며 본문 하단과 분리한다. 마지막은 질문과 여러 방향의 벡터이며 고유값 용어·다음 장 예고·별도 엔드카드를 넣지 않는다.
