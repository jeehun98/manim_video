# 해석적 정수론 0–7장 음성 통합 롱폼

`python longforms/analytic_number_theory/full_00_07/build.py`

각 장의 무음 영상과 exports/해석적_정수론_0.mp3~7.mp3를 번호대로 결합한다. 음성과 영상의 속도를 유지하며 음성이 더 길면 마지막 프레임을 유지한다. 1080p60·48kHz 모노 AAC. 각 장을 먼저 결합한 후 영상을 잇고, 최종 음성은 원본에서 1회 인코딩하여 AAC 경계 패딩 누적을 방지한다.

출력: 장별 analytic_number_theory_00_voiced.mp4~07_voiced.mp4, 통합 analytic_number_theory_full_00_07_longform.mp4, 장별/통합 SRT, MP4 챕터, analytic_number_theory_youtube_description.txt. 기존 무음 영상과 MP3는 보존한다. verification.json에 입력 해시·구간 길이·검증 결과를 기록한다.
