# 초월수 1~5편 음성 포함 롱폼

`exports/초월_1.mp3`부터 `초월_5.mp3`까지를 같은 번호의 최종 영상과 먼저 결합한 뒤 연결한다. 원본 영상·음원은 보존한다. 음성을 자르거나 배속하지 않으며 영상보다 긴 부분은 각 편의 마지막 화면을 유지한다.

```powershell
py -3.12 longforms/transcendental_numbers/full_01_05/build.py
```

결과는 `exports/transcendental_numbers_full_01_05_longform.mp4`, 각 편 음성 결합본 `transcendental_numbers_chapter_01_voiced.mp4`~`05_voiced.mp4`, 설명용 구간만 담은 `transcendental_numbers_youtube_chapters.txt`. 새 통합 SRT나 전체 유튜브 설명문은 생성하지 않는다. 영상에 이미 있는 자막은 유지된다.

출력은 1920×1080, 30fps, AAC 48kHz mono. 개별 결합본의 오디오를 디코딩하고 정확한 프레임 대응 샘플 수로 맞춘 뒤 연결해 AAC 경계 패딩의 누적을 방지한다. 최종 영상은 영상 스트림 복사로 재인코딩을 줄인다. 각 편과 최종본의 길이·프레임·스트림을 확인하고 최종 전체 디코딩을 검사한다. 입력 해시, 정확한 경계와 보정 길이는 verification.json에 기록한다.

첫 편은 도입과 1장을 포함하므로 설명용 타임스탬프는 00:00 도입과 00:51 1장을 나누고, 이후 편의 실제 시작 시각을 따른다.
