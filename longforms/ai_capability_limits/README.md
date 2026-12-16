# 인간은 인공지능의 능력을 어디까지 인식할 수 있을까?

[녹음 기준 대본](narration.md) · [자막](captions.srt) · 8장 50씬 · 1920×1080 30 fps. master_script.md는 녹음 이전의 10장 초안이다. 실제 제작 기준은 exports/인공지능_인식.mp3 및 동명 SRT의 120개 구간이다. scenes/01_example은 템플릿으로 렌더 대상에서 제외된다.

저장소 루트에서 Python 3.12, Manim 0.21.0, Pillow 12.3, PyAV 18.1과 Windows 맑은 고딕, Cambria, Segoe UI 사용. Manim 곡선과 보간, Pillow 합성, PyAV의 FFmpeg 라이브러리로 영상과 음성을 처리한다.

1. `.venv/Scripts/python longforms/ai_capability_limits/prepare.py`로 씬 명세와 대본 생성
2. `.venv/Scripts/python longforms/ai_capability_limits/check.py`로 대표 화면 확인
3. `.venv/Scripts/python longforms/ai_capability_limits/build.py`로 장면 렌더 및 최종 음원 결합. 숫자 인수로 씬 시작 문장 번호를 지정해 개별 렌더하고, mux 인수로 기존 클립을 재조립할 수 있다. 출력은 exports/인공지능_인식_롱폼.mp4다.

최종 음성은 원본을 한 번에 AAC로 변환해 씬 경계에서 잘리지 않도록 했다.

## 자료와 해석 범위

- [필기 시연 보도](https://eu.36kr.com/zh/p/4113315275396997)와 [파쇄 문서 시연 보도](https://www.blockmedia.co.kr/archives/1179600)는 개인이 공개한 사례다. 독립 재현이나 원본 전체 대조를 확인하지 못했다.
- [Berkeley Lab의 Roofline 모델](https://amcr.lbl.gov/departments/computer-science-department/ppan/roofline-performance-model/)을 참고했다. 그래프는 개념도다.
- [Schaeffer 외, NeurIPS 2023](https://papers.neurips.cc/paper_files/paper/2023/hash/adc98a266f45005c403b8311ca7e8bd7-Abstract-Conference.html)에서 다룬 지표 효과를 독립 문자 예시로 설명한다.
- [Li 외, Othello](https://arxiv.org/abs/2210.13382), [Nanda 외, 모듈러 덧셈](https://arxiv.org/abs/2301.05217)은 각각 별도의 연구 모델이다. GPT-6.3의 내부 작동 방식으로 일반화하지 않는다.

