# 페르마의 마지막 정리에서 무너진 수학적 상식

대수적 수 Chapter 3 쇼츠. 사용자 확정 31문장·179초, 9:16 1080×1920 60fps. 음원 미제공으로 무음·전체 자막.

- [대본](narration.md) · [발음 원고](tts_script.txt) · [제작 기준](brief.md) · [장면 명세](spec.md)
- [소스](scene.py) · [타이밍](timing.json) · [검증](verification.json)

```powershell
py -3.12 longforms/algebraic_numbers/chapter_03/build.py --preview --scene 10
py -3.12 longforms/algebraic_numbers/chapter_03/build.py --jobs 3
```

`--scene 1`~`--scene 15`로 독립 렌더한다. 출력: `exports/algebraic_numbers_chapter_03_short.mp4`, 동명의 SRT. 원본 대본 파일의 로컬 수정은 보존했다.

## 음성 결합본과 썸네일

`exports/페르마,_노름.mp3` 결합: `exports/algebraic_numbers_chapter_03_short_voiced.mp4`. 179.50초, 1080×1920 60fps, AAC 음성. 원래 179초 영상의 마지막 화면을 0.5초 연장했으며 내레이션은 잘라내지 않았다. 기존 자막 시각 유지.

썸네일: `exports/algebraic_numbers_chapter_03_thumbnail.png`. 내장 image_gen으로 생성·교정. 딥 네이비, 아이보리 제목, 절제된 골드와 부분 격자. 썸네일 격자는 a+b√−5의 계수 좌표 (a,b)로 표시한다.
