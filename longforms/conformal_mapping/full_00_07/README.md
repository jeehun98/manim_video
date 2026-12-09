# 등각사상 0–7장 음성 통합 롱폼

원본 exports/등각사상_0.mp3–등각사상_7.mp3을 같은 번호의 영상에 결합했다. 0번은 60초 인트로(conformal_mapping_01_long.mp4), 1번은 98초 본편 1장(conformal_mapping_chapter01_long.mp4)이다. 원본 음성은 자르거나 속도를 바꾸지 않았다. 음원이 더 긴 부분은 마지막 화면을 유지한다.

통합 영상: exports/conformal_mapping_full_00_07_longform.mp4

15분 45.2초 · 1920×1080 · 30fps · 28,356프레임 · AAC 48kHz mono · 8개 MP4 챕터 · 152개 자막 구간.

장별 음성 영상: exports/conformal_mapping_00_voiced.mp4–conformal_mapping_07_voiced.mp4. 통합 SRT와 유튜브 설명문도 exports에 저장했다. 마지막 자막은 음원 보존을 위해 추가한 화면 유지 구간까지 연장한다.

재현: `python longforms/conformal_mapping/full_00_07/build.py`

음성·화면 대조: `python longforms/conformal_mapping/full_00_07/verify_alignment.py`

verification.json: 원본 해시, 장별 길이와 시작 시각, 해상도·프레임·음성, 전체 디코딩 검사. alignment_verification.json: 원본 MP3와의 구간별 상관·시차 및 각 장의 첫·마지막 원본 화면 비교. AAC 장 경계 패딩 누적을 막기 위해 영상은 장별 음성 영상에서 추출해 연결하고, 최종 음성은 원본 MP3들을 정확한 샘플 경계로 연결하여 한 번 인코딩했다.

장별 음성 결합본

- [0장 · 공간을 바꾸어 문제를 푸는 수학](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_00_voiced.mp4)
- [1장 · 공간의 변환과 기하학적 왜곡](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_01_voiced.mp4)
- [2장 · 복소미분과 등각사상](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_02_voiced.mp4)
- [3장 · 일차분수변환과 영역의 변환](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_03_voiced.mp4)
- [4장 · 복소 삼각함수와 새로운 좌표계](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_04_voiced.mp4)
- [5장 · 공간이 변해도 보존되는 방정식](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_05_voiced.mp4)
- [6장 · 복잡한 영역의 온도 분포 구하기](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_06_voiced.mp4)
- [7장 · 리만 사상 정리와 공간을 바꾸어 문제를 푸는 수학](C:/Users/as042/OneDrive/Desktop/manim_video/exports/conformal_mapping_07_voiced.mp4)
