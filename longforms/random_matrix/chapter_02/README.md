# 2장 — 행렬의 구조와 고유값

사용자 확정 10문장·71초. 문장 종료 시각은 **4, 9, 18, 24, 33, 42, 49, 59, 64, 71초**. 16:9 1920×1080, 30fps, 전체 원문 자막. 음원 미제공으로 무음이며, 이전 장과 자동 통합하거나 다음 장을 덧붙이지 않는다.

## 실행

프로젝트 루트에서 Python 3.12 / Manim Community 0.21.0 / NumPy / FFmpeg·FFprobe / LaTeX / Malgun Gothic 사용.

```powershell
python longforms/random_matrix/chapter_02/prepare.py
python longforms/random_matrix/chapter_02/build.py --preview --scene 8
python longforms/random_matrix/chapter_02/build.py
```

`--scene 1`부터 `--scene 10`까지 독립 교체 가능. `--preview`는 854×480 30fps 대표 씬 검수용. 소스·공통 도구·수치 자료·타이밍·해상도·fps의 SHA256이 같을 때만 기존 렌더를 재사용한다. 최종 조립은 프레임별 타임스탬프를 다시 생성해 71초·2130프레임을 보장한다.

- 영상: `exports/random_matrix_ch02_71s_final.mp4`
- 별도 자막: `exports/random_matrix_ch02_71s_final.srt`
- 씬별 렌더: `media/random_matrix_ch02/final/01.mp4` … `10.mp4`
- 확정 대본: `master_script.md`, `tts_script.txt`
- 시간·인덱스: `timing.json`, `manifest.json`, `scenes.yaml`
- 계산 확인: `numerical_verification.json`
- 자동 검사: `verification_final.json`

## 수학과 연출

A=[[2,1],[1,2]]의 고유값은 3,1이며 정규직교 고유벡터를 Q의 열로 배치한다. Q는 45도 회전행렬이다. 단위원 위 v(theta)와 실제 Av(theta)를 같은 원점에서 표시하고 45도와 135도에서 정지한다. 고유벡터는 v!=0 조건을 표시한다.

R=[[0,-1],[1,0]]은 실수 비영 벡터를 항상 90도 회전시키므로 실수 고유벡터가 없다. 고유값 ±i는 벡터의 끝점과 별개인 복소 스펙트럼 공간에 표시한다. 대칭성 조건은 실수 행렬에 대해 진술한다.

49–59초에서는 먼저 같은 A를 고유기저에서 diag(3,1)로 나타내고, 이후 고유값을 (2.5,1), (2.5,-0.6)으로 바꾸며 A=QDQ^T 값도 함께 변경한다. 후자는 실제 다른 행렬이라는 문구를 표시한다. 단위원의 상은 실제 행렬곱으로 계산하며 음수 고유값은 해당 벡터의 반전으로 표현한다.

고차원 실험은 seed=20261207, 상삼각 독립 N(0,1)을 대칭 복사한 10×10·100×100 행렬이며 실제 eigvalsh 값만 사용한다. 이 장에서는 sqrt(n) 정규화를 아직 도입하지 않는다. 큰 행렬 히트맵은 일부 원소다. 100개 고유값은 중복을 포함하며 스펙트럼으로 행렬 전체를 복원할 수 있다고 주장하지 않는다. 반원 곡선·밀도 히스토그램은 이번 장에 제시하지 않는다.

0·1장 색상·폰트·수식·화살표·히트맵 도구를 재사용하며 본문과 고정 자막 영역을 분리한다. 마지막은 서로 다른 세 행렬의 실제 스펙트럼을 비교하는 관찰 화면으로 마친다.
