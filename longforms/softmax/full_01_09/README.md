# 소프트맥스 1–9장 음성 통합 롱폼

완성본: [softmax_full_01_09_longform.mp4](../../../exports/softmax_full_01_09_longform.mp4)

13분 2.833초 · 1920×1080 · 30fps · AAC 48kHz 모노. 장별 원본 MP3를 전체 길이로 보존하며 재생 속도는 변경하지 않았다. 각 장 음원이 화면보다 조금 길어 마지막 프레임을 0.133–0.767초 유지했다. 기존 무음 영상은 보존했다.

- [통합 자막](../../../exports/softmax_full_01_09_longform.srt) (130구간)
- [유튜브 설명문·챕터](../../../exports/softmax_youtube_description.txt)

## 음성이 포함된 장별 영상

- [1장 — 왜 지수함수로 확률을 만들까?](../../../exports/softmax_01_voiced.mp4) · 83.667초
- [2장 — 점수의 차이를 확률의 비율로](../../../exports/softmax_02_voiced.mp4) · 79.433초
- [3장 — 불확실성을 나타내는 엔트로피](../../../exports/softmax_03_voiced.mp4) · 67.367초
- [4장 — 확률분포를 선택하는 최적화](../../../exports/softmax_04_voiced.mp4) · 139.133초
- [5장 — 물리학의 열평형과 볼츠만 분포](../../../exports/softmax_05_voiced.mp4) · 79.333초
- [6장 — 온도가 확률분포를 바꾸는 방식](../../../exports/softmax_06_voiced.mp4) · 74.767초
- [7장 — 최적값과 LogSumExp의 미분](../../../exports/softmax_07_voiced.mp4) · 105.433초
- [8장 — 확률분포를 학습한다는 것](../../../exports/softmax_08_voiced.mp4) · 116.533초
- [9장 — 인공지능과 물리학에서 발견한 공통 구조](../../../exports/softmax_09_voiced.mp4) · 37.167초

## 재생성 및 검증

`python longforms/softmax/full_01_09/build.py`

`python longforms/softmax/full_01_09/verify_audio.py`

장별 소스 SHA-256, 영상·음성 길이와 챕터 시작 시각은 verification.json에 보관한다. 통합 음성은 원본 MP3에서 한 번 인코딩하여 AAC 접합 지연의 누적을 피했다. 모든 장의 시작·중간·끝에서 원본과 장별/통합 음성의 상관계수가 0.98 이상이며, 결합 영상 패킷의 해시와 전체 디코딩을 확인했다.
