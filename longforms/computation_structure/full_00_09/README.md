# 계산의 구조 0–9장 음성 통합 롱폼

실행: `python longforms/computation_structure/full_00_09/build.py`

기존 무음 챕터 00–09와 `exports/계산_0.mp3`–`계산_9.mp3`를 번호별로 먼저 결합하고 이어 붙인다. 원본 영상과 음원은 보존한다. 기존 해석적 정수론 통합 도구를 재사용해 1080p30·48kHz 모노 AAC로 제작한다.

음성과 애니메이션의 속도·장면 내부 시각은 유지한다. 음성이 영상보다 0.05–0.95초 길어 30fps 프레임 경계까지 마지막 화면과 마지막 자막을 유지한다. 장별 연장 범위는 verification.json에 기록한다. 그에 맞춰 통합 SRT의 다음 장 시작 시각과 유튜브 타임스탬프를 갱신한다. 최종 음성은 원본 MP3들을 샘플 단위로 연결한 뒤 한 번 인코딩하여 장별 AAC 패딩 누적을 방지한다.

결과: `exports/computation_structure_00_voiced.mp4`–`09_voiced.mp4` 및 장별 SRT, `exports/computation_structure_full_00_09_longform.mp4` 및 통합 SRT, `exports/computation_structure_youtube_description.txt`. MP4 안에도 10개 챕터가 포함된다. youtube/description.txt·chapters.txt·captions_ko.srt도 새 길이 기준으로 갱신한다. 이전 자료는 이 폴더의 before_audio_* 파일에 보존한다.

검사: 장별·전체 프레임 수와 해상도·음성/영상 길이·챕터 경계·213개 자막의 연속 범위 및 전체 FFmpeg 디코딩. `python longforms/computation_structure/full_00_09/check_audio.py`는 각 장의 앞/뒤 음성 3초 구간을 원본과 대조한다.

검수 완료: 1357.900초·40,737프레임·1920×1080·30fps·10개 MP4 챕터·213개 자막. 전체 영상/음성 디코딩 통과. 각 장의 앞·뒤 20개 3초 음성 구간이 정확한 누적 시각에서 원본과 일치했다. 연장된 마지막 화면 및 챕터 전환 핵심 화면 확인.
