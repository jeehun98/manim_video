# 0장 — 난수로 만든 행렬에서 발견하는 수학적 세계

사용자 확정 7문장과 종료 시각 **4, 14, 19, 28, 36, 44, 51초**에 맞춘 51초 인트로. 16:9, 1920×1080, 30fps. 전체 원문 자막 포함. **TTS 음원이 제공되지 않아 무음**이며 오디오 트랙을 생성하지 않는다. 추가 타이틀 유지 시간이나 다음 장 영상은 붙이지 않는다.

## 제작·실행

프로젝트 루트에서 Python 3.12, Manim Community 0.21.0, NumPy, SciPy, FFmpeg/FFprobe, LaTeX, Malgun Gothic 사용.

```powershell
python longforms/random_matrix/chapter_00/prepare.py
python longforms/random_matrix/chapter_00/build.py --preview --scene 4
python longforms/random_matrix/chapter_00/build.py
```

`--scene 1`부터 `--scene 7`까지 해당 구간만 다시 렌더할 수 있다. `--preview`는 854×480, 30fps 검수용이며 전체 미리보기는 기본 제작 단계가 아니다. 소스·수치 데이터·타이밍·렌더 설정의 SHA256이 같은 영상만 재사용한다. 전체 build는 7개 클립을 concat하고 프레임 수·해상도·무음·문장별 시간 연속성·자막 범위를 검사한다.

- 최종 영상: `exports/random_matrix_ch00_51s_final.mp4`
- 별도 자막: `exports/random_matrix_ch00_51s_final.srt`
- 씬별 렌더: `media/random_matrix_ch00/final/01.mp4` … `07.mp4`
- 자동 검증: `verification_final.json`
- 확정 대본: `master_script.md`, 발음 원고: `tts_script.txt`
- 타이밍·씬 인덱스: `timing.json`, `manifest.json`, `scenes.yaml`

## 수학과 연출

난수 seed는 20261205. 상삼각 독립 N(0,1)과 대칭 복사 후 sqrt(n) 정규화. n=10/100/1000 및 독립 표본 3개의 실제 eigvalsh 결과를 캐시한다. 큰 행렬의 히트맵은 일부 원소만 표시하며 고유값은 전체 행렬에서 계산한다. 히스토그램은 동일한 bin과 밀도 눈금을 사용한다.

분포 비교는 정규·U[-sqrt(3),sqrt(3)]·공정 ±1, 각각 n=600. 상관 변화는 n=180, 고정 대칭·반대칭 Gaussian 기초 행렬을 결합해 비대각 상관계수 rho=1→0을 조절하고 대각 분산은 1로 유지한다. 복소 고유값의 인접 표본 사이 점 대응만 최소비용으로 연결하며, 프레임 중간 보간은 연출이다. 반원 밀도를 원판으로 변형하지 않는다.

신호 실험은 n=260, 고정 W, u=(1,…,1)/sqrt(n), theta=0→3.1. 실제 eigvalsh 결과를 사용한다. 반원은 극한 밀도이며 유한 표본의 최댓값이 정확히 2 또는 theta+1/theta인 것으로 그리지 않는다. 표본 평균 곡선은 독립 곱과 제곱을 실제 반복 추출한 결과다.

데이터 구름은 합성 데이터, 에너지 준위는 개념도다. 제타 영점은 첫 양의 비자명 영점 8개의 허수부를 사용하며 이 작은 표본으로 GUE 통계를 검증했다고 주장하지 않는다. GUE 연결은 추측으로 표기한다.

참고: [반원 법칙](https://terrytao.wordpress.com/2010/02/02/254a-notes-4-the-semi-circular-law/), [타원 법칙](https://arxiv.org/abs/1208.5883), [유한 계수 섭동](https://arxiv.org/abs/0910.2120).
