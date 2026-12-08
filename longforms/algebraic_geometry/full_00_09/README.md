# 대수기하학 0–9장 음성 포함 롱폼

`exports/대수기하_0.mp3`부터 `_9.mp3`까지 번호가 같은 영상에 먼저 결합한 뒤 전체를 연결한다. 원본 영상·음원을 보존하며 속도 변경과 음성 자르기를 하지 않는다. 긴 음성은 장별 마지막 화면 유지로 수용한다.

```powershell
python longforms/algebraic_geometry/full_00_09/build.py
python longforms/algebraic_geometry/full_00_09/verify_audio.py
```

산출물: 장별 `algebraic_geometry_XX_voiced.mp4`, 통합 `algebraic_geometry_full_00_09_longform.mp4`, 통합 SRT, 유튜브 설명 및 챕터 타임스탬프. MP4에도 10개 챕터를 기록한다.
