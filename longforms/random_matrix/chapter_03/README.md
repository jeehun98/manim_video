# 3장 — 위그너 반원 법칙

사용자 확정 12문장·87초. 종료 시각 **2, 13, 21, 26, 37, 44, 53, 56, 62, 71, 80, 87초**를 그대로 적용한다. 16:9 1920×1080, 30fps, 원문 전체 자막 포함. 음원 미제공으로 무음이다. 이전 장 자동 통합이나 다음 장 추가는 하지 않는다.

## 실행

프로젝트 루트에서 Python 3.12, Manim Community 0.21.0, NumPy, FFmpeg·FFprobe, LaTeX, Malgun Gothic 사용.

```powershell
python longforms/random_matrix/chapter_03/prepare.py
python longforms/random_matrix/chapter_03/build.py --preview --scene 5
python longforms/random_matrix/chapter_03/build.py
```

`--scene 1`부터 `--scene 12`까지 독립 렌더 가능. 대표 씬 미리보기는 854×480 30fps. 렌더 캐시는 공통 함수·설정, 해당 씬 메서드, 데이터, 타이밍, 공통 도구 및 렌더 설정의 해시로 검사한다. 특정 씬 메서드만 수정하면 해당 클립만 재렌더한다. 최종 합본은 프레임별 타임스탬프를 재구성해 87초·2610프레임을 검증한다.

- 영상: `exports/random_matrix_ch03_87s_final.mp4`
- 별도 자막: `exports/random_matrix_ch03_87s_final.srt`
- 씬별 영상: `media/random_matrix_ch03/final/01.mp4` … `12.mp4`
- 대본: `master_script.md`, `tts_script.txt`
- 타이밍·인덱스: `timing.json`, `manifest.json`, `scenes.yaml`
- 계산 확인: `numerical_verification.json`
- 최종 검사: `verification_final.json`

## 수치 실험과 정확성

NumPy default_rng(42)에서 n=5,10,50,100,500,1000 순서로 표준정규 행렬을 생성하고 상삼각·대각을 독립 추출한 뒤 하삼각에 대칭 복사한다. 각 행렬 전체에서 eigvalsh를 계산하며 정규화는 동일 표본의 고유값을 sqrt(n)으로 나눈다. 초기 작은 행렬들의 범위는 첨부 콘티와 같은 seed·생성 순서를 사용한다. 이후 n=1000 독립 표본 세 개를 추가 생성한다.

큰 행렬은 실제 상단 일부 원소를 고정 색상 기준의 히트맵으로 표시한다. 셀을 100만 개 만들지 않는다. 행렬에서 고유값으로의 연결은 전체 행렬의 계산 결과이며 원소를 고유값으로 직접 옮기지 않는다.

히스토그램은 모든 표본을 포함하는 [-2.6,2.6] 범위, 고정 bin 너비0.2를 사용한다. 각 높이는 N_j/(n*dx)이며 모든 실제 밀도의 면적 합1과 표시 범위 밖 표본 부재를 검증한다. 막대의 수평 폭도 실제 bin 너비를 사용한다. 표본 변동을 임의로 매끈하게 만들지 않는다.

정규화는 고정 눈금에서 고유값 위치를 먼저 압축한 후 관찰 눈금을 확대한다. 62초 전에는 이론 반원 곡선을 표시하지 않는다. 이후 파란 막대는 실제 경험적 분포, 황금 곡선은 rho(x)=sqrt(4-x^2)/(2*pi), |x|<=2인 극한 밀도다. 두 축의 화면상 단위 길이는 다르다. 유한 표본을 정확한 반원으로 바꿔 그리지 않는다.

원소의 독립성은 상삼각·대각에 대해 성립하며 대칭 위치는 같은 확률변수다. 정리 조건은 평균0·분산1·대칭 쌍 외 독립과 sqrt(n) 정규화를 명시한다. 마지막은 원소의 정규분포와 고유값의 반원 분포 사이에 놓인 실제 5×5 행렬로 돌아가며 마친다.
