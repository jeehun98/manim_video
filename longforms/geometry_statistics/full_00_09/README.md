# 기하학으로 바라보는 통계학 · 0–9장 음성 통합 롱폼

실행: `py -3.12 longforms/geometry_statistics/full_00_09/build.py`

`exports/기하통계_0.mp3`부터 `_9.mp3`까지를 같은 번호의 `geometry_statistics_XX_long.mp4`와 먼저 결합한다. 기존 무음 영상과 원본 음원은 보존한다. 속도 변경이나 음성 자르기 없이 음원이 더 긴 부분은 마지막 프레임으로 채우고 30fps 프레임 경계까지 무음을 더한다.

장별 결과는 `exports/geometry_statistics_00_voiced.mp4`부터 `_09_voiced.mp4`까지다. 최종 `geometry_statistics_full_00_09_longform.mp4`는 장별 결과의 영상을 순서대로 연결하며, AAC 경계 패딩과 재압축 손실 누적을 피하기 위해 최종 음성은 원본 MP3에서 정확한 장별 샘플 길이로 연결해 한 번 인코딩한다. 1920×1080, 30fps, 48kHz 모노 AAC. MP4 내부 챕터와 장별/통합 SRT 포함 별도 제공.

설명란 문안: `youtube_description.txt` 및 `exports/geometry_statistics_youtube_description.txt`. 정확한 챕터 시작 시각: `chapters.ffmetadata`, `verification.json`. 입력 해시, 음성 전체 보존과 마지막 화면 유지 시간, 영상 프레임 수, SRT 연속성, 전체 디코드를 기록한다.

음성 동기 검증: `py -3.12 longforms/geometry_statistics/full_00_09/check_audio.py`. 원본과 장별/최종 음성의 시작·중간·끝 부근을 디코딩해 동일한 시간 위치에서 비교한다.

## 장별 음성 포함 영상

| 장 | 영상 |
| --- | --- |
| 0 | [기하학으로 바라보는 통계학](../../../exports/geometry_statistics_00_voiced.mp4) |
| 1 | [데이터와 벡터 공간](../../../exports/geometry_statistics_01_voiced.mp4) |
| 2 | [평균의 기하학적 의미](../../../exports/geometry_statistics_02_voiced.mp4) |
| 3 | [표본분산과 자유도](../../../exports/geometry_statistics_03_voiced.mp4) |
| 4 | [공분산과 벡터의 내적](../../../exports/geometry_statistics_04_voiced.mp4) |
| 5 | [상관계수와 벡터의 각도](../../../exports/geometry_statistics_05_voiced.mp4) |
| 6 | [선형회귀와 정사영](../../../exports/geometry_statistics_06_voiced.mp4) |
| 7 | [다중선형회귀와 결정계수](../../../exports/geometry_statistics_07_voiced.mp4) |
| 8 | [주성분 분석과 새로운 좌표계](../../../exports/geometry_statistics_08_voiced.mp4) |
| 9 | [통계학에서 발견하는 기하학적 구조](../../../exports/geometry_statistics_09_voiced.mp4) |
