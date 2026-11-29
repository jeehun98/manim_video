# 더 정확한 수가 더 좋은 수일까?

사용자 제공 확정 대본 87문장, 문장 종료 시각 기준 **591초(9분 51초)**. 16:9 1920×1080, 30fps, 41개 독립 교체 가능한 Manim 씬.

사용자 제공 `exports/정밀도.mp3`를 전체 길이 그대로 결합했다. 전체 내레이션 87문장을 영상 하단에 직접 표시한다. 영어 용어·기호·숫자는 발음 표기 대신 `Symplectic Euler`, `A·B`, `√2`, `38%` 등으로 표기한다. 원래 문장 종료 시각을 유지하며 최대 2줄, 38px로 배치한다. 본문은 비율을 유지해 1696×954로 조정하고 별도의 하단 자막 영역을 확보한다.

## 실행

```powershell
py -3.12 longforms/precision_and_structure/check.py
py -3.12 longforms/precision_and_structure/check_animation.py
py -3.12 longforms/precision_and_structure/build.py --preview --scene 18
py -3.12 longforms/precision_and_structure/build.py
py -3.12 longforms/precision_and_structure/verify_motion.py
py -3.12 longforms/precision_and_structure/add_narration_captions.py
py -3.12 longforms/precision_and_structure/mux_audio.py
```

음성 포함 최종 결과: `exports/precision_and_structure_591s_with_audio.mp4`, 같은 이름의 `.srt`. 영상은 591초이며 음원 전체 길이 591.152초를 보존한다. `verification_with_audio.json`에서 영상 패킷 보존, 시작 파형 일치, 10개 챕터와 음원 길이를 검증했다. `precision_and_structure_591s_animated_captioned.mp4`는 무음 자막본이고 `precision_and_structure_591s_animated_final.mp4`는 자막 합성 원본이다. 씬별 캐시는 `media/precision_and_structure/final/`. 특정 씬만 다시 만들 때 `--scene 18`처럼 실행하고, 전체 명령으로 변경된 씬을 검증·재조립한 뒤 자막·음성 합성 명령을 실행한다. 캐시는 공유 소스·타이밍·인덱스·렌더 설정 해시가 같은 경우에만 사용한다.

유튜브 설명: `exports/precision_youtube_description.txt` (10개 챕터 포함). 썸네일: `exports/precision_thumbnail.jpg`, 내장 ImageGen 생성 원본과 프롬프트는 `thumbnail_source.png`, `thumbnail_prompt.txt`에 보관한다.

## 문장에 대응하는 애니메이션

41개 씬은 `animation.py`의 독립 연출 메서드를 사용한다. 단순한 전체 화면 페이드 대신 데이터 입력·자릿수 갱신·회전·뉴턴 보정·에너지 교환·궤적 생성·정사각형 제거와 회전·연분수 유도·블록 치환과 재배열·행렬 묶음 재사용이 실제 오브젝트 변화로 진행된다. 모든 연출은 기존 591초와 문장별 종료 시각 안에서 실행한다.

`animation_plan.json`과 각 씬 `spec.md`에 설명별 동작을 기록하며, 각 씬 `animation_audit.json`은 실제 애니메이션 시작·종료·설명 의미를 기록한다. `check_animation.py`는 전 씬의 타임라인·화면 경계·완료 상태를 렌더 전 점검한다. 긴 전체 미리보기를 중복 제작하지 않고 분할·수식 유도·행렬 재사용 등의 대표 씬으로 동작을 먼저 검수한다.

도구: Python 3.12, Manim 0.21.0, FFmpeg·ffprobe, MiKTeX, Malgun Gothic.

## 자료와 검증

- `master_script.md`, `storyboard.md`: 제공된 원문 보존.
- `timing.json`, `manifest.json`, `scenes.yaml`: 실제 제공 시각, 추정 배분 없음.
- 각 씬 `spec.md`, `script.txt`, `scene.py`: 주장·화면·확정 길이·독립 렌더 진입점.
- `numerical_verification.json`: 분할 계수, 에너지 계산, 비가환 행렬의 직접 곱과 재귀 곱 비교, 추드노프스키 실제 계산값, 레이아웃 검사.
- `verification_final.json`: 최종 프레임 수·해상도·fps·길이 및 씬별 소스 해시.
- `display_captions.json`, `captions.srt`: 발음 대신 화면용 영문·숫자 표기를 사용하는 전체 자막. 원문·TTS는 유지한다.
- `caption_verification.json`: 자막 포함 최종본의 길이·프레임 수·챕터·최대 줄 수·원본 및 자막 해시.
- `motion_verification.json`: 제목 영역을 제외한 실제 렌더에서 각 씬의 초반·중반·후반 모두 화면 변화가 존재하는지 확인. 의미의 적절성은 문장별 연출 기록과 대표 씬 시각 검수로 별도 확인한다.
- `qa/`: 핵심 화면 검수용 이미지.

NASA/JPL 사례 출처: [How Many Decimals of Pi Do We Really Need?](https://www.jpl.nasa.gov/edu/news/how-many-decimals-of-pi-do-we-really-need/).

AI 성능 막대는 벤치마크가 아닌 개념도이며, 광학 파형은 실제 전기장 시뮬레이션이 아니다. 재귀 계산의 이점은 균일한 두 종류 층의 전체 전달행렬에 한정한다. 1차 심플렉틱 오일러의 에너지 오차는 이 진동자와 적절한 시간 간격에서 제한되며 정확한 에너지 보존을 뜻하지 않는다.
