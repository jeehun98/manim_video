# 4장 — 고유값을 직접 계산하지 않는 방법: 대각합과 모멘트

사용자 확정 13문장·91초. 종료 시각 **7, 14, 18, 28, 36, 39, 51, 59, 63, 68, 76, 86, 91초**. 16:9 1920×1080, 30fps, 원문 전체 자막 포함. 음원 미제공으로 무음이다. 이전 장 통합이나 다음 장 제작은 포함하지 않는다.

## 실행

프로젝트 루트, Python 3.12 / Manim Community 0.21.0 / NumPy / FFmpeg·FFprobe / LaTeX / Malgun Gothic.

```powershell
python longforms/random_matrix/chapter_04/prepare.py
python longforms/random_matrix/chapter_04/build.py --preview --scene 12
python longforms/random_matrix/chapter_04/build.py
```

`--scene 1`부터 `--scene 13`까지 독립 렌더 가능. 대표 씬 미리보기는 854×480 30fps. 공통 함수·설정과 해당 씬 메서드, 공통 도구, 데이터, 타이밍, 렌더 설정의 해시가 같을 때만 캐시를 재사용한다. 마지막 합본은 프레임 타임스탬프를 재구성해 91초·2730프레임으로 검증한다.

- 영상: `exports/random_matrix_ch04_91s_final.mp4`
- 별도 자막: `exports/random_matrix_ch04_91s_final.srt`
- 씬별 렌더: `media/random_matrix_ch04/final/01.mp4` … `13.mp4`
- 확정 원문: `master_script.md`, `tts_script.txt`
- 시간·인덱스: `timing.json`, `manifest.json`, `scenes.yaml`
- 계산 검증: `numerical_verification.json`
- 최종 검사: `verification_final.json`

## 수학과 실험

앞 장의 실제 표본 고유값과 행렬 데이터를 재사용한다. 2×2 예제 A=[[2,1],[1,2]]는 고유값1,3이며 k=1,2,3,4에서 대각합4,10,28,82와 모멘트2,5,14,41을 수치 검증한다. A²=[[5,4],[4,5]]를 실제 곱셈으로 확인한다. 대각합은 화면에 주대각선의 합이라고 명시한다.

모멘트 m_k(A)=Tr(A^k)/n=sum(lambda_i^k)/n은 경험적 고유값 분포의 원점 기준 모멘트다. 두 번째 모멘트를 일반적으로 분산과 동일시하지 않는다. 퍼짐 비교는 평균0을 유지하는 명시적 예제이며 실제 값으로 평균과 제곱평균을 계산한다.

대칭행렬에서는 Tr(A²)=sum_ij aij*aji=sum_ij aij². 합은 모든 n²개 위치에 대해 이루어지므로 비대각 독립 변수도 두 위치에서 두 번 포함된다. 대각·상삼각의 평균0·분산1인 모형에서 모든 위치의 E[aij²]=1, 따라서 E[m2(A)]=n이다. 이 기댓값 계산에는 모든 위치의 독립성이 필요하지 않다.

W=A/sqrt(n)이면 m2(W)=m2(A)/n이며 E[m2(W)]=1. 기댓값과 실제 표본 모멘트를 구분해 표시한다. Monte Carlo 확인은 seed=20261208, n=10,50,100 각각200회이며, 원소별 제곱합으로 계산해 고유값 계산을 사용하지 않는다. 앞 장의 고유값은 시각적 비교와 별도 수치 검증에만 사용한다. 두 번째 모멘트 하나만으로 반원 분포를 결정한다고 주장하지 않는다.

색상·폰트·수식·화살표·히트맵은 0장 도구를 재사용한다. 가상 작업 공간에서 행렬·스펙트럼·모멘트·기댓값을 연결하며 자막은 화면 하단에 고정한다. 마지막은 네 원소의 닫힌 인덱스 곱으로 관찰 범위를 좁히며 그래프·다음 장 예고·엔드카드를 넣지 않는다.
