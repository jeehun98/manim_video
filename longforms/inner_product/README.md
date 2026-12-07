

## 음성 포함 통합 롱폼

exports/inner_product_full.mp4 — 1398.633초 (23분 18.63초), 41959프레임, 1920×1080, 30fps, AAC 48kHz. 내적_0.mp3부터 내적_9.mp3까지 전체 음성을 사용한다. 원래 장 영상의 재생 속도를 보존하며, 음원을 자르지 않도록 장 끝을 0.133–0.933초 유지한다. 원본 영상과 MP3는 보존했다.

장별 결과: exports/inner_product_00_voiced.mp4부터 inner_product_09_voiced.mp4 및 동명 자막. 통합 자막: exports/inner_product_full.srt. 유튜브 설명란: exports/inner_product_youtube_description.txt.

조립: py -3.12 longforms/inner_product/assemble.py
검증: py -3.12 longforms/inner_product/verify_assembly.py

30개 음성 상관 검사, 10개 장 시작 이미지 비교, 챕터 메타데이터, 235개 자막의 연속성, 정확한 프레임 수, 전체 디코딩 검사 통과. 상세 근거: assembly_verification.json.
