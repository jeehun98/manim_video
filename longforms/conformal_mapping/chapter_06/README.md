# 6장. 복잡한 영역의 온도 분포 구하기

128초 · 20문장 · 9개 독립 씬 · 1920×1080 30fps · 음원 미제공으로 무음.

렌더: `python longforms/conformal_mapping/chapter_06/build.py`
검사: `python longforms/conformal_mapping/chapter_06/verify.py`

원래 영역 π/6<x<π/3, 0<y<1에서 S=100y. 사인함수로 각 온도 띠의 점을 이동시키며 최종 해 U(w)=100 Im(arcsin w)를 얻는다. 열유속 방향은 -i cos(z) 방향이고 크기는 100k/|cos(z)|로 달라진다. 역함수는 선택된 영역에 대응하는 가지를 사용한다. 제공 문장과 종료 시각을 그대로 반영했다.
