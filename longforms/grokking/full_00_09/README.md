# Grokking 0–9장 음성 통합 롱폼

`exports/인공지능공식_0.mp3`부터 `_3.mp3`까지를 기존 part_01–04 영상에 순서대로 결합한 뒤 연결한다. 음성·영상의 재생 속도를 바꾸지 않고, 음원 전체를 보존하도록 각 구간의 마지막 프레임을 유지한다. 완성본에는 논리적 10개 장의 MP4 챕터가 포함된다.

실행: `py -3.12 longforms/grokking/full_00_09/build.py`

- 전체 영상: `exports/grokking_full_00_09_longform.mp4`
- 음성 결합 구간: `exports/grokking_part_01_voiced.mp4`–`grokking_part_04_voiced.mp4`
- 전체 자막: `exports/grokking_full_00_09_longform.srt`
- 유튜브 설명문: `exports/grokking_youtube_description.txt`
- 챕터만 복사: `youtube_chapters.txt`
- 검증 기록: `verification.json`

각 MP3를 48kHz로 변환하고 정확한 구간 샘플 수로 패딩한 뒤 연결하여 전체 음성은 AAC로 한 번 인코딩한다. 각 구간의 AAC 파일을 직접 이어 붙일 때 생길 수 있는 경계 패딩을 피한다. 자막·챕터 시각은 최종 구간 길이와 일치시킨다. 원본 무음 MP4와 MP3는 보존한다.
